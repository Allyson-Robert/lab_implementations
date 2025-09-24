from analysis.data.data_processors.scatter_data.iv_data_processor import IVScatterDataProcessor
from analysis.data.data_processors.scatter_data.scatter_data_processor import ScatterDataProcessor
from analysis.data.data_types.scatter_data.generic_scatter import GenericScatterData
from analysis.devices.workers.device_worker import DeviceWorkerCore
from analysis.plotters.scatter_data_plotter import ScatterDataPlotter
from analysis.plotters.histogram_plotter import HistogramPlotter
from analysis.data.data_processors.scatter_data.iv_data_processor import IVScatterDataProcessor
from analysis.data.data_types.scatter_data.iv_scatter import IVData
from analysis.devices.workers.device_worker import DeviceWorkerCore
from analysis.plotters.scatter_data_plotter import ScatterDataPlotter


class IMO_Degradation(DeviceWorkerCore):

    def __init__(self, device, dataspec, plot_type, options):
        # super() delegates method calls to a parent
        super().__init__(device, dataspec, plot_type)

        self.presentation = None
        self.time_evolved = None
        self.legend_title = None
        self.options = options
        self.set_data_type(IVData)
        self.set_processor_type(IVScatterDataProcessor)

    def set_options(self, presentation: bool, time_evolved: bool, legend_title: str, *args, **kwargs):
        self.presentation = presentation
        self.time_evolved = time_evolved
        self.legend_title = legend_title

    # Maybe this should be taken care of by a general IV thing
    def plot_iv(self, title):
        """
        Show the scatter plot of the raw current_voltage characteristic for all files
        """
        # IV curves should be plotted as a scatter plot
        plotter = ScatterDataPlotter(title, "voltage", "current")
        plotter.ready_plot(self.data_processors, self.options)
        plotter.draw_plot()

    def plot_jsc(self, title):
        """
        Show the temperature dependence of the short circuit current
        """
        for lbl in self.data_processors:
            print(self.data_processors)
        plotter = ScatterDataPlotter(title, "temperature", "isc")
        raise NotImplementedError

    def plot_voc(self, title):
        """
        Show the temperature dependence of the open circuit voltage
        """
        raise NotImplementedError

    def plot_ff(self, title):
        """
        Show the temperature dependence of the fill factor
        """
        raise NotImplementedError

    def plot_pce(self, title):
        """
        Show the temperature dependence of the power conversion efficiency
        """
        raise NotImplementedError