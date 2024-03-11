from devices.workers.device_worker import DeviceWorkerCore
from plotters.scatter_data_plotter import ScatterDataPlotter
from data import PDSData
from data.data_processors import PDSDataProcessor


class PDS(DeviceWorkerCore):
    def __init__(self, device, fileset, plot_type, options):
        # super() delegates method calls to a parent
        super().__init__(device, fileset, plot_type)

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
