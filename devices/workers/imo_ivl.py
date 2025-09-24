from analysis.data.data_processors.scatter_data.iv_data_processor import IVScatterDataProcessor
from analysis.data.data_processors.scatter_data.scatter_data_processor import ScatterDataProcessor
from analysis.data.data_types.scatter_data.generic_scatter import GenericScatterData
from analysis.devices.workers.device_worker import DeviceWorkerCore
from analysis.plotters.scatter_data_plotter import ScatterDataPlotter
from analysis.plotters.histogram_plotter import HistogramPlotter


class IMO_IVL(DeviceWorkerCore):

    def __init__(self, device, dataspec, plot_type, options):
        # super() delegates method calls to a parent
        super().__init__(device, dataspec, plot_type)

        pass

    def set_options(self, x_title: str, y_title: str, legend_title: str, *args, **kwargs):
        pass

    def plot(self, title):
        """
        Show the scatter plot
        """
        pass

    def plot_distribution(self, title):
        """
        Show a histogram
        """
        pass