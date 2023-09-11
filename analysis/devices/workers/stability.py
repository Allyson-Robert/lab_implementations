from analysis.data.data_processors.scatter_data.iv_stability_data_processor import IVStabilityDataProcessor
from analysis.data.data_types.scatter_data.iv_scatter import IVData
from analysis.devices.workers.device_worker import DeviceWorkerCore
from analysis.plotters.iv_stability_plotter import IVStabilityPlotter
from fileset.fileset import Fileset


class Stability(DeviceWorkerCore):
    def __init__(self, device, fileset, plot_type, options):
        # super() delegates method calls to a parent
        super().__init__(device, fileset, plot_type)

        self.cell_area = None
        self.relative = None
        self.log_time = None
        self.export = None
        self.legend_title = None
        self.options = options
        self.colours = None

        self.iv_stability_processors = None

    def set_options(
            self,
            export: bool,
            log_time: bool,
            relative: bool,
            cell_area: float,
            legend_title: str,
            *args,
            **kwargs
    ):
        self.export = export
        self.log_time = log_time
        self.relative = relative
        self.cell_area = cell_area
        self.legend_title = legend_title

    def set_data(self, fileset: Fileset):
        assert fileset.get_structure_type() == "structured"

        # Initialise an empty dict and get the required filepaths
        filepaths = fileset.get_filepaths()
        start_date = fileset.get_experiment_date()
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

        self.colours = fileset.get_colours()

    def plot_four(self, title):
        plotter = IVStabilityPlotter(title)
        plotter.ready_plot(self.iv_stability_processors, self.legend_title, colours=self.colours)
        plotter.draw_plot(export=self.export, log_time=self.log_time, relative=self.relative, cell_area=self.cell_area)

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
