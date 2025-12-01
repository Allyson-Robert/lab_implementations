from implementations.data.data_processors.scatter_data.iv_stability_data_processor import IVStabilityDataProcessor
from implementations.data.data_types.scatter_data.iv_scatter import IVData
from contracts.device_worker import DeviceWorkerCore
from implementations.plotters.iv_stability_plotter import IVStabilityPlotter
from dataspec_manager.dataspec import DataSpec


class Stability(DeviceWorkerCore):
    def __init__(self, device, dataspec, plot_type, options):
        # super() delegates method calls to a parent
        super().__init__(device, dataspec, plot_type, options)
        raise NotImplementedError("Refactor underway, raising error to avoid confusion.")

        self.cell_area = None
        self.relative = None
        self.log_time = None
        self.export = None
        self.legend_title = None
        self.colours = None

        self.iv_stability_processors = None

    # def set_options(
    #         self,
    #         export: bool,
    #         log_time: bool,
    #         relative: bool,
    #         cell_area: float,
    #         legend_title: str,
    #         *args,
    #         **kwargs
    # ):
    #     self.export = export
    #     self.log_time = log_time
    #     self.relative = relative
    #     self.cell_area = cell_area
    #     self.legend_title = legend_title
    def set_options(self, legend_title: str, *args, **kwargs):
        self.legend_title = legend_title

    def set_data(self, dataspec: DataSpec):
        assert dataspec.get_structure_type() == "grouped_by_dir"

        # Initialise an empty dict and get the required filepaths
        filepaths = dataspec.get_filepaths()
        start_date = dataspec.get_experiment_date()
        self.iv_stability_processors = {}

        # Progress housekeeping
        nr_of_files = len(filepaths)
        counter = 0

        # Read the data and instantiate a processor for each cell
        for solar_cell in filepaths:
            processors_list = []
            for iv_curve in filepaths[solar_cell]:
                iv_data = IVData(iv_curve)
                iv_data.read_file(filepaths[solar_cell][iv_curve])
                processors_list.append(iv_data)

            self.iv_stability_processors[solar_cell] = IVStabilityDataProcessor(processors_list, start_date)

            # Emit progress signal
            counter += 1
            self.progress.emit(int(100*counter/nr_of_files))

        # Err: 'DataSpec' object has no attribute 'get_colours'. Did you mean: 'set_colours'?
        self.colours = dataspec.get_all_colours()
        self.options.add_option(label="colours", value=self.colours)

    def plot_four(self, title):
        plotter = IVStabilityPlotter(title)
        plotter.ready_plot(self.iv_stability_processors, self.options)
        plotter.draw_plot()

    def plot_isc(self, title):
        raise NotImplementedError

    def plot_jsc(self, title):
        raise NotImplementedError

    def plot_voc(self, title):
        raise NotImplementedError

    def plot_ff(self, title):
        raise NotImplementedError

    def plot_mpp(self, title):
        raise NotImplementedError

    def plot_isc_voc_scatter(self, title):
        raise NotImplementedError

    def plot_eff(self, title):
        raise NotImplementedError
