from analysis.data.data_processors.scatter_data.ftir_data_processor import FTIRDataProcessor
from analysis.data.data_types.scatter_data.ftir_scatter import FTIRData
from analysis.devices.workers.device_worker import DeviceWorkerCore
from analysis.plotters.scatter_data_plotter import ScatterDataPlotter


class FTIR(DeviceWorkerCore):

    def __init__(self, device, dataspec, plot_type, options):
        # super() delegates method calls to a parent
        super().__init__(device, dataspec, plot_type)

        self.x_title = None
        self.y_title = None
        self.legend_title = None
        self.options = options
        self.options.add_option(label="experiment_datetime", value = dataspec.get_experiment_date())
        self.data_processors = None

        self.set_data_type(FTIRData)
        self.set_processor_type(FTIRDataProcessor)

    def set_options(self, legend_title: str, *args, **kwargs):
        self.legend_title = legend_title
        self.options.add_option("sort_x_array", value = True)
        self.options.add_option("vertical_gridlines", value = True)

    def plot(self, title):
        """
        Show the scatter plot
        """
        plotter = ScatterDataPlotter(title, "wavenumber", "transmittance")
        plotter.ready_plot(self.data_processors, self.options)
        plotter.draw_plot()