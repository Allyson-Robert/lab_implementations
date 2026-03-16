from contracts.plotter_options import PlotterOptions
from implementations.data.data_processors.iv_stability_data_processor import IVStabilityDataProcessor
from implementations.data.data_processors.grouped_iv_stability_data_processor import GroupedIVStabilityDataProcessor
from implementations.data.data_types.iv_scatter import IVData
from contracts.device_worker import DeviceWorkerCore
from implementations.plotters.iv_stability_plotter import IVStabilityPlotter
from dataset_manager.dataset import DataSet


class Stability(DeviceWorkerCore):
    def __init__(self, device, dataset, plot_type, options: PlotterOptions):
        # super() delegates method calls to a parent
        super().__init__(device, dataset, plot_type, options)

        self.cell_area = None
        self.relative = None
        self.log_time = None
        self.export = None
        self.legend_title = None
        self.colours = None

        self.iv_stability_processors = None
        self.group_processors = None

    def set_data(self, dataset: DataSet):
        if not dataset.get_structure_type() == "dirlabelled":
            raise ValueError("Incorrect DataSet structure, must be set to 'dirlabelled' for Stability plotting.")

        # Initialise an empty dict and get the required filepaths
        filepaths = dataset.get_filepaths()
        start_date = dataset.get_experiment_date()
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

            # Label stability processors by cell label
            self.iv_stability_processors[solar_cell] = IVStabilityDataProcessor(processors_list, start_date)

            # Emit progress signal
            counter += 1
            self.progress.emit(int(100*counter/nr_of_files))

        # Err: 'DataSpec' object has no attribute 'get_colours'. Did you mean: 'set_colours'?
        self.colours = dataset.get_all_colours()
        self.options.add_option(label="colours", value=self.colours)

        # Default to isc, voc, mpp_power, and fill_factor
        self.options.add_option(label="time", value="time_differences")
        self.options.add_option(label="isc", value="isc")
        self.options.add_option(label="voc", value="voc")
        self.options.add_option(label="mpp_power", value="mpp_power")
        self.options.add_option(label="fill_factor", value="fill_factor")

    def plot_four(self, title):
        plotter = IVStabilityPlotter(title)
        plotter.ready_plot(self.iv_stability_processors, self.options)
        plotter.draw_plot()

    def plot_grouped_four(self, title):
        # Reorganise the processors into a dict[str, GroupedIVStabilityDataProcessor]
        self.group_processors = self._group_ivstabilitydataprocessors()

        # Overwrite default isc, voc, mpp_power, and fill_factor to collect mean and ci
        self.options.update_option(label="time", value="time_grid")
        self.options.add_option(label="draw ci", value=False)

        # If colours are defined, use first of each group
        if self.colours is not None:
            group_colours = {}
            for group in self.group_processors:
                for cell in self.group_processors[group].iv_stab_procs:
                    # Check if the cell has an assigned colour, if so use it for the group and break
                    if cell in self.colours and self.colours[cell] is not None:
                        group_colours[group] = self.colours[cell]
                        break
            # Add the group colours to options (overwriting any cell-level colours)
            self.options.update_option(label="colours", value=group_colours)

        # Call le plotter
        plotter = IVStabilityPlotter(title)
        plotter.ready_plot(self.group_processors, self.options)
        plotter.draw_plot()

    def _group_ivstabilitydataprocessors(self) -> dict[str, GroupedIVStabilityDataProcessor]:
        # Get group labels from dataset (sample label - sample group)
        group_mapping = self.dataset.get_groups()
        groups = set(group_mapping.values())

        # Prepare the proper data structure for the GroupedIVStabilityDataProcessor Dict[str, Dict[str, IVStabilityDataProcessor]]
        group_processors = {}
        for group in groups:
            group_processors[group] = {}

        # Group the IVStabilityDataProcessors
        for cell in self.iv_stability_processors:
            print(f"Processing cell: {cell}")
            cell_group = group_mapping[cell]
            group_processors[cell_group][cell] = self.iv_stability_processors[cell]

        # Replace the lists of IVStabilityDataProcessors with GroupedIVStabilityDataProcessors
        start_date = self.dataset.get_experiment_date()
        for group in group_processors:
            print(f"Creating GroupedIVStabilityDataProcessor for group: {group}")
            group_processors[group] = GroupedIVStabilityDataProcessor(group, group_processors[group], start_date)

        return group_processors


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
