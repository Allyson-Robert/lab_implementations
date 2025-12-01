from implementations.data.data_processors.scatter_data.fluorescence_data_processor import FluorescenceScatterDataProcessor
from implementations.data.data_types.scatter_data.fluorescence_scatter import FluorescenceData
from contracts.device_worker import DeviceWorkerCore
from implementations.plotters.scatter_data_plotter import ScatterDataPlotter


class PTI(DeviceWorkerCore):
    def __init__(self, device, dataspec, plot_type, options):
        # super() delegates method calls to a parent
        super().__init__(device, dataspec, plot_type, options)
        raise NotImplementedError("Refactor underway, raising error to avoid confusion.")

        self.legend_title = None
        self.set_data_type(FluorescenceData)
        self.set_processor_type(FluorescenceScatterDataProcessor)

    def set_options(self, legend_title: str, *args, **kwargs):
        self.legend_title = legend_title

    def plot(self, title):
        """
        Show the fluorescence spectrum
        """
        plotter = ScatterDataPlotter(title, "wavelength", "fluorescence")
        plotter.ready_plot(self.data_processors, self.options)
        plotter.draw_plot()
