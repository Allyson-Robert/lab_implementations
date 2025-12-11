from contracts.plotter_options import PlotterOptions
from implementations.data.data_processors.absorbance_data_processor import AbsorbanceScatterDataProcessor
from implementations.data.data_types.absorbance_scatter import AbsorbanceData
from contracts.device_worker import DeviceWorkerCore
from implementations.plotters.scatter_data_plotter import ScatterDataPlotter
from implementations.plotters.cie1931_plotter import CIE1931Plotter


class DW2000(DeviceWorkerCore):
    def __init__(self, device, dataset, plot_type, options: PlotterOptions):
        # super() delegates method calls to a parent
        super().__init__(device, dataset, plot_type, options)

        self.presentation = None
        self.set_data_type(AbsorbanceData)
        self.set_processor_type(AbsorbanceScatterDataProcessor)

    def normal_plot(self, title):
        plotter = ScatterDataPlotter(title, "wavelength", "absorbance", self.options)
        plotter.ready_plot(self.data_processors, self.options)
        plotter.draw_plot()

    def colour_plot(self, title):
        """
            Deconvolves an UV-Vis spectrum into its component colours according to the CIE1931 standard.
        """
        # Plot should be saved near the DataSet
        self.options.add_option(label="save_location", value=self.dataset.get_location())

        # Prepare plot
        plotter = CIE1931Plotter(title)
        plotter.ready_plot(self.data_processors, self.options)
        plotter.draw_plot()

        # Inform user
        self.console_print.emit(f"CIE1931 plot saved as {title.replace(' ', '_')}.png", "result")

        # for dp in self.data_processors:
        #     coordinates = self.data_processors[dp].get_data("cie_coordinates", selected_illuminant=self.options.get_option("illuminant"))
        #     self.console_print.emit(f"{dp} CIE Coordinates: {coordinates}", "result")

    def rainbow_plot(self, title, legend):
        # FEATURE REQUEST: Add a rainbow plotting thing for a single file
        raise NotImplementedError
