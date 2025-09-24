from analysis.data.data_processors.scatter_data.absorbance_data_processor import AbsorbanceScatterDataProcessor
from analysis.data.data_types.scatter_data.absorbance_scatter import AbsorbanceData
from analysis.devices.workers.device_worker import DeviceWorkerCore
from analysis.plotters.scatter_data_plotter import ScatterDataPlotter


class DW2000(DeviceWorkerCore):
    def __init__(self, device, dataspec, plot_type, options):
        # super() delegates method calls to a parent
        super().__init__(device, dataspec, plot_type)

        self.presentation = None
        self.options = options
        self.options.add_option(label="experiment_datetime", value = dataspec.get_experiment_date())
        self.legend_title = None
        self.set_data_type(AbsorbanceData)
        self.set_processor_type(AbsorbanceScatterDataProcessor)

    def set_options(self, presentation: bool, legend_title: str, *args, **kwargs):
        self.presentation = presentation
        self.legend_title = legend_title

    def normal_plot(self, title):
        plotter = ScatterDataPlotter(title, "wavelength", "absorbance")
        plotter.ready_plot(self.data_processors, self.options)
        plotter.draw_plot()

    def rainbow_plot(self, title, legend):
        # FEATURE REQUEST: Add a rainbow plotting thing for a single file
        raise NotImplementedError
