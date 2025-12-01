from contracts.device_worker import DeviceWorkerCore
from implementations.plotters.scatter_data_plotter import ScatterDataPlotter
from implementations.data.data_types.pds_data import PDSData
from implementations.data.data_processors.pds_data_processor import PDSDataProcessor


class IMO_PDS(DeviceWorkerCore):
    def __init__(self, device, dataspec, plot_type, options):
        # super() delegates method calls to a parent
        super().__init__(device, dataspec, plot_type)
        raise NotImplementedError("Refactor underway, raising error to avoid confusion.")

        self.normalise = None
        self.legend_title = None
        self.options = options
        self.set_data_type(PDSData)
        self.set_processor_type(PDSDataProcessor)

    def set_options(self, legend_title: str, normalise: bool = None, *args, **kwargs):
        self.normalise = normalise
        self.legend_title = legend_title

    def plot(self, title):
        """
        Show the absorbance spectrum
        """
        plotter = ScatterDataPlotter(title, "wavelength", "signal")
        plotter.ready_plot(self.data_processors, self.options)
        plotter.draw_plot()
