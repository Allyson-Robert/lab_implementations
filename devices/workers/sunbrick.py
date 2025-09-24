from analysis.data.data_processors.scatter_data.iv_data_processor import IVScatterDataProcessor
from analysis.data.data_types.scatter_data.iv_scatter import IVData
from analysis.devices.workers.device_worker import DeviceWorkerCore
from analysis.plotters.scatter_data_plotter import ScatterDataPlotter
from utils.custom_datetime import CustomDatetime
import json


class Sunbrick(DeviceWorkerCore):
    """
         Implements the plotting function for the Sunbrick devices.
         Relevant data types and processors are IVData and IVScatterDataProcessor.
    """
    def __init__(self, device, fileset, plot_type, options):
        super().__init__(device, fileset, plot_type)

        self.presentation = None
        self.time_evolved = None
        self.legend_title = None
        self.options = options
        self.options.add_option(label="experiment_datetime", value = dataspec.get_experiment_date())
        self.set_data_type(IVData)
        self.set_processor_type(IVScatterDataProcessor)

    def set_options(self, presentation: bool, time_evolved: bool, legend_title: str, *args, **kwargs):
        self.presentation = presentation
        self.time_evolved = time_evolved
        self.legend_title = legend_title

    def plot_fulliv(self, title):
        plotter = ScatterDataPlotter(title, "voltage", "current")
        self._scatter_plot(plotter)

    def plot_iv(self, title):
        plotter = ScatterDataPlotter(title, "forward_voltage", "forward_current")
        self._scatter_plot(plotter)

    def plot_fullpv(self, title):
        plotter = ScatterDataPlotter(title, "voltage", "power")
        self._scatter_plot(plotter)

    def plot_pv(self, title):
        plotter = ScatterDataPlotter(title, "forward_voltage", "forward_power")
        self._scatter_plot(plotter)

    def _scatter_plot(self, plotter: ScatterDataPlotter):
        plotter.ready_plot(self.data_processors, self.options)
        plotter.draw_plot()

    def print_parameters(self, *args, **kwargs):
        # Get the parameters
        parameter_dict = {}
        for lbl in self.data_processors:
            parameter_dict[lbl] = self.data_processors[lbl].get_data("parameters")
        formatted_parameters = json.dumps(parameter_dict)

        # Write them to a file in a default dir
        # TODO: Magic String, make this a setting/config
        current_datetime = CustomDatetime().get_current_timestamp()
        with open(rf"C:\Users\lucp8023\Downloads\{current_datetime}_parameters.txt", "w+") as dumpfile:
            dumpfile.write(formatted_parameters)
        print(formatted_parameters)
