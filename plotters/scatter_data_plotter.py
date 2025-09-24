import datetime

from utils.calc.datetime_diiference_to_hours import datetime_difference_to_hours
from analysis.utils.create_custom_colormap import underlying_mechanism_cmap
from analysis.data.data_processors.data_processors import DataProcessor
from utils.plot_preppers.show_colourscale import show_colourscale
from utils.plot_preppers.scatter_prep import scatter_prepper
from utils.plot_preppers.export_to_svg import get_svg_config
from analysis.plotters.plotter_options import PlotterOptions
from analysis.plotters.plotter import Plotter
from analysis.utils.get_colour import get_colour
import plotly.graph_objects as go
import plotly.colors


class ScatterDataPlotter(Plotter):
    def __init__(self, title, x_observable: str, y_observable: str):
        self.time_range = None
        self.title = title
        self.fig = go.Figure()
        self.x_observable = x_observable
        self.y_observable = y_observable

        self.data_processors = None
        self.time_evolved = None
        self.experiment_time = None

        self.line = {"size": 1}
        self.colorscale = plotly.colors.qualitative.Plotly
        self.colours = None
        self.titles_set = False
        self.sort_x_array = False

    def ready_plot(self, data_processors: dict[str, DataProcessor], options: PlotterOptions):
        self.fig = scatter_prepper(self.fig)
        self.fig.update_layout(
            title={'text': self.title},
        )

        # Add legend if title is specified
        legend_title = options.get_option("legend_title")
        if legend_title:
            self.fig.update_layout(legend_title=legend_title)
        else:
            self.fig.update_layout(showlegend=False)

        # Define data processors to use
        self.data_processors = data_processors

        # Define line properties
        if options.get_option("presentation") or options.get_option("time_evolved"):
            self.line = dict(size = 1)

        # No longer works using the markers
        if options.get_option("presentation"):
            self.line["width"] = 5

        # Get the experiment time
        self.experiment_time = options.get_option("experiment_datetime")

        if options.get_option("time_evolved"):
            #self.colorscale = plotly.colors.get_colorscale("Magenta_r")
            self.colorscale = underlying_mechanism_cmap
            self.time_evolved = True

            times = []
            for index, lbl in enumerate(self.data_processors):
                # FIXME: I should grab or compute the elapsed time here so I can use it

                # Grab and plot data
                scatter = self.data_processors[lbl]
                times.append(scatter.get_data("elapsed_time", experiment_datetime=self.experiment_time))
            self.time_range = max(times)

        # Process data if needed
        normalise = options.get_option('normalise')
        if normalise != "None":
            self.y_observable = f"{normalise}_normalised"

        if options.get_option("sort_x_array"):
            self.sort_x_array = True

        if options.get_option("vertical_gridlines"):
            self.fig.update_xaxes(
                showgrid=True,  # Enable major gridlines
                gridcolor='lightgray',  # Color for major gridlines
                gridwidth=1,  # Make major gridlines solid
                griddash='solid',  # Solid major gridlines
                layer="below traces",  # Ensure gridlines extend fully
                minor=dict(
                    showgrid=True,  # Enable minor gridlines
                    gridcolor="lightblue",  # Color for minor gridlines
                    gridwidth=0.5,  # Thinner minor gridlines
                    griddash="dot",  # Make minor gridlines dotted
                    nticks=10
                ),
            )

        colours = options.get_option("colours")
        if colours is not None:
            self.colours = colours

    def set_axes_titles(self, x_title, y_title):
        self.fig.update_layout(
            xaxis_title=x_title,
            yaxis_title=y_title,
        )
        self.titles_set = True

    def draw_plot(self, *args, **kwargs):
        # FEATURE REQUEST: Draw plots with errors
        for index, lbl in enumerate(self.data_processors):
            #FIXME: I should grab or compute the elapsed time here so I can use it

            # Grab and plot data
            scatter = self.data_processors[lbl]

            # Set line colour for current line sequentially (discrete), according to time (continuous), or from dataspec
            if self.line is not None:
                if self.time_evolved is not None:
                    value = scatter.get_data("elapsed_time", experiment_datetime=self.experiment_time) / self.time_range
                else:
                    value = index

                # Check for colour or use discrete scale
                if self.colours[lbl] is not None:
                    self.line["color"] = self.colours[lbl]
                else:
                    self.line["color"] = get_colour(self.colorscale, value)
                self.line["colorscale"] = self.colorscale

            self.fig.add_trace(go.Scatter(
                x=scatter.get_data(self.x_observable, *args, **kwargs),
                y=scatter.get_data(self.y_observable, *args, **kwargs),
                # Set the elapsed time as customdata for the colourbar
                customdata=[datetime_difference_to_hours(scatter.get_data("elapsed_time", experiment_datetime=self.experiment_time))],
                mode='markers+lines',
                name=scatter.get_data('label'),
                marker=self.line
            ))

            # Update layout to disable sorting if needed
            if self.sort_x_array:
                self.fig.update_layout(
                    xaxis=dict(
                        range=scatter.get_data("range", *args, **kwargs),
                    )
                )

        # Grab axis titles from observables if they have not yet been externally set
        if not self.titles_set:
            self.set_axes_titles(
                scatter.get_units(self.x_observable),
                scatter.get_units(self.y_observable)
            )

        # Show a colourbar for time evolved data
        if self.time_evolved:
            self.fig = show_colourscale(self.colorscale, self.fig)

        self.fig.show(config=get_svg_config())
