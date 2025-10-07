from analysis.data.data_processors.scatter_data.scatter_data_processor import ScatterDataProcessor
from analysis.data.data_types.scatter_data.aalto_eqe_scatter import AaltoEQEScatter
from analysis.devices.workers.device_worker import DeviceWorkerCore
from analysis.plotters.scatter_data_plotter import ScatterDataPlotter
from analysis.plotters.histogram_plotter import HistogramPlotter


class Aalto_EQE(DeviceWorkerCore):

    def __init__(self, device, dataspec, plot_type, options):
        # super() delegates method calls to a parent
        super().__init__(device, dataspec, plot_type)

        self.x_title = None
        self.y_title = None
        self.legend_title = None
        self.options = options
        self.options.add_option(label="experiment_datetime", value=dataspec.get_experiment_date())
        self.data_processors = None

        self.set_data_type(AaltoEQEScatter)
        self.set_processor_type(ScatterDataProcessor)

    def set_options(self, x_title: str, y_title: str, legend_title: str, *args, **kwargs):
        self.x_title = x_title
        self.y_title = y_title
        self.legend_title = legend_title

    def plot(self, title):
        """
        Show the scatter plot
        """
        plotter = ScatterDataPlotter(title, "independent", "dependent")
        plotter.ready_plot(self.data_processors, self.options)
        plotter.set_axes_titles(self.x_title, self.y_title)
        plotter.draw_plot()