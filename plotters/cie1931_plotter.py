import os
from contracts.plotter import Plotter
from contracts.plotter_options import PlotterOptions

from implementations.data.data_processors.absorbance_data_processor import AbsorbanceScatterDataProcessor as AbsDP

from implementations.utils.plot_preppers.empty_cie import get_empty_cie_diagram

class CIE1931Plotter(Plotter):
    def __init__(self, title: str):
        self.title = title
        self.processors = {}
        self.options = None
        self.fig = None
        self.ax = None

    def ready_plot(self, processors: dict[str, AbsDP], options: PlotterOptions):
        """
        processors: list[DataProcessor] or single DataProcessor,
                    but internally stored as a list.
        options   : dict (e.g. {"title": "CIE Diagram"})
        """
        self.processors = processors
        self.options = options
        self.fig, self.ax = get_empty_cie_diagram()

        # Prepare save location
        location = os.path.dirname(self.options.get_option("save_location"))
        filename = self.title.replace(" ", "_") + ".png"
        save_as = f"{location}/{filename}"
        self.options.add_option(label="save_as", value=save_as)

    def draw_plot(self):
        """
        Create an empty CIE diagram and plot all processor points
        with labels and scaled markers.
        """

        for label in self.processors:
            # Extract values from processor
            selected_illuminant = self.options.get_option("illuminant")
            x, y = self.processors[label].get_data("cie_coordinates", selected_illuminant=selected_illuminant)

            if x is None or y is None:
                # Skip processors without coordinates
                continue

            # Plot marker
            self.ax.scatter(
                [x],
                [y],
                s=45,
                label=label,
                zorder=5,
            )
        legend = self.options.get_option("legend_title")
        if legend is not None:
            self.fig.legend(title=legend,
                loc="upper left",
                bbox_to_anchor=(1.02, 1),   # push legend outside the axes
                borderaxespad=0
            )
        self.ax.set_title(self.title)
        self.fig.savefig(self.options.get_option('save_as'), dpi=300, bbox_inches="tight")