from contracts.data_processors import DataProcessorCore
from implementations.data.data_types.lbic_image import LBICImage
from implementations.utils.calc.lbic.plot_histogram_with_gaussians import plot_histogram_with_gaussians
from implementations.utils.calc.list_calc import flatten_matrix
from implementations.utils.calc.lbic.apply_lbic_notch_filter import build_lbic_notch_mask
from implementations.utils.calc.lbic.current_peak_assignment import *
import numpy as np


class LBICImageProcessor(DataProcessorCore):
    def __init__(self, lbic_image: LBICImage):
        super().__init__(lbic_image)

        self.data = lbic_image
        self._processing_functions = {
            "current_list": self.flatten_currents,
            "positive_current": self.get_positive_current,
            "positive_current_list": self.flatten_positive_current,
            "filtered_current": self.get_filtered_currents,
            "decomposed_currents": self.get_decomposed_currents,
            "frequency": self.get_frequencies,
            "filtered_frequency": self.get_filtered_frequencies,
            "cluster_currents": self.get_cluster_image,
            "kx_axis": self.get_kx_axis,
            "ky_axis": self.get_ky_axis,
            "horizontal_profile": self.get_horizontal_profile,
            "vertical_profile": self.get_vertical_profile,
            "diagonal_profile": self.get_diagonal_profile,
            "currents_in_area": self.get_currents_in_area
        }
        self.processed_data = {}
        for key in self._processing_functions:
            self.processed_data[key] = None

        self._processed_observables = self.processed_data.keys()

    def validate_observables(self, *args):
        # Checks whether all desired observables can be obtained for this data and catches relevant errors
        for observable in args:
            self.get_data(observable)

    def get_data(self, observable: str, *args, **kwargs):
        # If observable is from raw data delegate to Data
        if observable in self.data.get_allowed_observables():
            return self.data.get_data(observable)

        # Compute processed data if needed
        if observable in self.processed_data.keys():
            if self.processed_data[observable] is None:
                self.processed_data[observable] = self._processing_functions[observable](*args, **kwargs)
            return self.processed_data[observable]['data']
        else:
            raise ValueError(f"LBICImageProcessor does not contain {observable} data")

    def flatten_currents(self, source: str, *args, **kwargs):
        currents = []
        match source:
            case "full":
                currents = self.get_data("current")
            case "area":
                currents = self.get_data(observable="currents_in_area", *args, **kwargs)
        try:
            data = flatten_matrix(currents)
        except ValueError:
            raise ValueError("LBIC Processor: No currents were found in data")

        return {"units": "$Current (A)$", "data": data}

    def get_positive_current(self, *args, **kwargs):
        currents = self.get_data("current")
        return {"units": "$Current ~(A)$", "data": np.abs(currents)}

    def flatten_positive_current(self, *args, **kwargs):
        currents = self.get_data("positive_current")
        try:
            data = flatten_matrix(np.abs(currents))
        except ValueError:
            raise ValueError("LBIC Processor: No currents were found in data")

        return {"units": "$Current ~(A)$", "data": data}

    def get_horizontal_profile(self, y_position: float = 0.0, *args, **kwargs):
        profile_index = np.abs([yval - y_position for yval in self.get_data("y_axis")]).argmin()
        data = self.get_data("current")[profile_index]
        return {"units": "$Current ~(A)$", "data": data}

    def get_currents_in_area(self, top_left_x=0, top_left_y=0, bottom_right_x=0, bottom_right_y=0, *args, **kwargs):
        step_size = self.get_data('step_size')
        top_left_x_index = round(top_left_x/step_size)
        top_left_y_index = round(top_left_y/step_size)
        bottom_right_x_index = round(bottom_right_x/step_size)
        bottom_right_y_index = round(bottom_right_y/step_size)

        if top_left_x_index == 0 and top_left_y_index ==0 and bottom_right_x_index == 0 and bottom_right_y_index == 0:
            raise ValueError("LBIC Processor: No area defined")

        currents = self.get_data("current")
        # currents_in_area = []
        # for row in currents[top_left_y_index:bottom_right_y_index+1]:
        #     current_row = []
        #     for item in row[top_left_x_index:bottom_right_x_index+1]:
        #         current_row.append(item)
        #     currents_in_area.append(current_row)
        currents_in_area = [current_row[top_left_x_index:bottom_right_x_index+1] for current_row in currents[top_left_y_index:bottom_right_y_index+1]]
        return {"units": "$Current ~(A)$", "data": currents_in_area}

    def get_filtered_currents(self, *args, **kwargs):
        masked_frequencies = self.get_data("filtered_frequency")
        filtered_currents = np.fft.ifft2(np.fft.ifftshift(masked_frequencies))
        return {"units": "$Current ~(A)$", "data": np.abs(filtered_currents)}

    def get_frequencies(self, *args, **kwargs):
        import numpy as np
        currents = np.asarray(self.get_data("current"))

        # Shift the currents down to have zero mean
        currents -= np.mean(currents)

        # Apply a windowing function to reduce edge effects
        wy = np.hanning(currents.shape[0])[:, None]
        wx = np.hanning(currents.shape[1])[None, :]
        currents = currents * (wy * wx)

        # Remove any linear trend to minimize spectral leakage
        currents -= np.mean(currents, axis=1, keepdims=True)

        # Compute the 2D FFT and center it before returning absolute values
        fft_output = np.fft.fftshift(np.fft.fft2(currents))

        return {"units": "$Frequency ~(1/mm)$", "data": np.abs(fft_output)}

    def get_filtered_frequencies(self, *args, **kwargs):
        kx = self.get_data("kx_axis")
        ky = self.get_data("ky_axis")
        freqs = self.get_data("frequency")
        mask = build_lbic_notch_mask(kx=kx, ky=ky)

        peak_replaced = (1-mask)*freqs
        return {"units": "$Frequency ~(1/mm)$", "data": mask*freqs}

    def get_decomposed_currents(self, *args, **kwargs):
        # Filter the currents histogram to remove background and outliers
        currents = self.get_data("current_list", source="full")
        histogram, bin_centers, bin_edges = compute_histogram(currents, bins=30000)
        filtered_histogram, filtered_bin_centers = filter_histogram_background(histogram, bin_centers)

        # Fit Gaussians to the filtered histogram and assign currents to the best Gaussian peak
        gaussians = fit_gaussians_to_histogram(filtered_histogram, filtered_bin_centers, max_components=6)

        # Visually check the histogram decomposition
        plot_histogram_with_gaussians(histogram, bin_centers, gaussians)

        # Label the image pixels according to their assigned Gaussian component
        sigma_cutoff = 3.0
        labels = assign_currents_to_gaussians(currents, gaussians, sigma_cutoff=sigma_cutoff)
        labelled_image = label_image_by_gaussians(image=self.get_data("current"), gaussians=gaussians, sigma_cutoff=sigma_cutoff)

        return {"units": "$Current ~(A)$", "data": labelled_image}

    def get_cluster_image(self, *args, **kwargs):
        from implementations.utils.calc.lbic.lbic_region_clustering import cluster_lbic_regions

        currents = np.asarray(self.get_data("current"))
        x_coords = np.asarray(self.get_data("x_axis"))
        y_coords = np.asarray(self.get_data("y_axis"))

        labelled_image, _ = cluster_lbic_regions(
            image=currents,
            x_coords=x_coords,
            y_coords=y_coords,
            method="dbscan",
            n_regions=5,
            bins=100,
            w_xy=1.0,
            w_i=0.3,
        )

        return {"units": "$Region~Label$", "data": labelled_image}

    def get_kx_axis(self, *args, **kwargs):
        return self.get_frequency_axes(axis="x_axis", *args, **kwargs)

    def get_ky_axis(self, *args, **kwargs):
        return self.get_frequency_axes(axis="y_axis", *args, **kwargs)

    def get_frequency_axes(self, axis="x_axis", *args, **kwargs):
        import numpy as np
        import re

        axis_data = self.get_data(axis)
        axis_units = re.search(r'\((.*?)\)', self.get_units(axis)).group(1)

        step_size = self.get_data("step_size")
        frequency = np.fft.fftfreq(len(axis_data), d=step_size)
        shifted_frequency = np.fft.fftshift(frequency)

        return {"units": f"$Frequency ~(1/{axis_units})$", "data": shifted_frequency}

    def get_vertical_profile(self, *args, **kwargs):
        raise NotImplementedError

    def get_diagonal_profile(self, *args, **kwargs):
        raise NotImplementedError
