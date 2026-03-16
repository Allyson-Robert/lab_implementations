import numpy as np

from implementations.data.data_processors.iv_stability_data_processor import IVStabilityDataProcessor
from utils.errors.errors import ObservableNotComputableError
from datetime import datetime
from utils.logging import decorate_class_with_logging, DEBUG_PLOTTER
import numpy as np


def _time_grid(times) -> np.ndarray:
    # Select latest start time and earliest end time
    min_time = max([min(t) for t in times])
    max_time = min([max(t) for t in times])

    # Grid between these two with 1000 pts
    time_grid = np.linspace(min_time, max_time, num=1000)

    return time_grid


@decorate_class_with_logging(log_level=DEBUG_PLOTTER)
class GroupedIVStabilityDataProcessor(IVStabilityDataProcessor):
    """
    This grouped iv stability will take all the ivdata within a group and get the time series from the IVStabilityDataProcessor
    It will then compute the averages and confidence intervals for each observable across the group. This allows to compare the time evolution of different groups (e.g. different sample types) in a single plot.

    """
    def __init__(self, group_label, iv_stab_procs: dict[str, IVStabilityDataProcessor], start_time: datetime):
        """
        This class_utils is a wrapper around IVStabilityDataProcessor that allows to group the data by a certain key (e.g. sample type).
        The data is then processed separately for each group and the results are stored in a dictionary.

        Args:
            group_label: The label for the group (e.g. sample type)
            iv_stab_procs: A dictionary of IVStabilityDataProcessor instances, keyed by the cell label
            start_time: The start time of the devices, used to compute elapsed time
        """

        # Cache the processors
        self.iv_stab_procs = iv_stab_procs
        self.label = group_label

        # Keep track of the function required to gather the data for the following observables
        self._processing_functions = {
            "isc": self.get_average,
            "isc_ci": self.get_ci,
            "voc": self.get_average,
            "voc_ci": self.get_ci,
            "mpp_power": self.get_average,
            "mpp_power_ci": self.get_ci,
            "fill_factor": self.get_average,
            "fill_factor_ci": self.get_ci,
        }

        # Hold the data
        self.processed_data = {}
        for key in self._processing_functions:
            self.processed_data[key] = None

        # Hold devices start time
        self.start_time = start_time

    def validate_observables(self, *args, **kwargs):
        # Explicitly deal with time_grid, which is a special case that doesn't have a direct observable in the underlying processors
        if "time_grid" in args:
            for processor in self.iv_stab_procs.values():
                processor.validate_observables("time_differences")
            # Remove time_grid from args to avoid confusion in the next step
            args = [arg for arg in args if arg != "time_grid"]

        # Go through the observables and strip them of the _mean suffix to get the underlying observable name
        underlying_observables = set()
        for observable in args:
            if observable.endswith("_mean"):
                underlying_observables.add(observable.removesuffix("_mean"))
            elif observable.endswith("_ci"):
                underlying_observables.add(observable.removesuffix("_ci"))
            else:
                underlying_observables.add(observable)

        # Validate the underlying observables for each processor in the group
        for processor in self.iv_stab_procs.values():
            processor.validate_observables(*underlying_observables)


        # Underlying IVStabilityDataProcessor instances handle validation themselves.
        return []

    def get_average(self, observable: str):
        import numpy as np

        # Call the raw data from the underlying processors and cache them
        labels = []
        times = []
        data_values = []
        for cell in self.iv_stab_procs:
            # Get data and times for individual cell
            current_times, current_data = self.iv_stab_procs[cell].get_data(observable.removesuffix("_mean"))

            times.append(current_times)
            data_values.append(current_data)
            labels.append(cell)

        # Feed the times to a helper to build a grid of common time points across the group
        time_grid = _time_grid(times)

        # Interpolate the individual cells to average later
        units = None
        time_series_data = []
        for t, c in zip(times, data_values):
            interpolated_data = np.interp(x=time_grid, xp=t, fp=c)
            time_series_data.append(interpolated_data)

        # Average the data across the different samples in the group
        averaged_data = np.mean(time_series_data, axis=0)

        # Compute the confidence interval based on the data
        Y = np.vstack(time_series_data)

        n = Y.shape[0]
        std = np.std(Y, axis=0, ddof=1)  # sample std
        sem = std / np.sqrt(n)

        z = 1.96  # 95% CI (normal approx)
        ci_low = averaged_data - z * sem
        ci_high = averaged_data + z * sem

        # Manually cache CI data as well, even though it's not currently used in the plotter, to avoid recomputing it if the user later requests it
        self.processed_data[observable.removesuffix("_mean") + "_ci"] = {"units": f"CI {units}", "data": (time_grid, ci_low, ci_high)}

        # return {"units": f"Avg {units}", "data": {"mean": averaged_data, "ci_low": ci_low, "ci_high": ci_high}}
        return {"units": f"Avg {units}", "data": (time_grid, averaged_data)}

    def get_ci(self, observable: str):
        # Check if CI data is already computed and cached
        if self.processed_data[observable] is not None:
            return self.processed_data[observable]

        # If not, compute it by calling get_average, which also caches the CI data
        self.get_average(observable.removesuffix("_ci") + "_mean")

        # Return the cached CI data (is already properly formatted)
        return self.processed_data[observable]