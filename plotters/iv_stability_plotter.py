from implementations.data.data_processors.iv_stability_data_processor import IVStabilityDataProcessor
from implementations.utils.plot_preppers.four_subplots_prepper import four_subplots_prepper
from implementations.utils.plot_preppers.export_to_svg import get_svg_config
from contracts.plotter_options import PlotterOptions
from contracts.plotter import Plotter
import plotly.graph_objects as go
import plotly.express as px
import plotly.colors
from implementations.utils.plotly_colour_helpers.get_plotly_colour import get_plotly_colour
from implementations.utils.plotly_colour_helpers.get_band_colour_from_trace_colour import get_band_colour_from_trace_colour
from utils.export_to_csv import export_to_csv
from utils.logging import decorate_class_with_logging, DEBUG_PLOTTER


@decorate_class_with_logging(log_level=DEBUG_PLOTTER)
class IVStabilityPlotter(Plotter):
    def __init__(self, title):
        self.options = None
        self.log_time = None
        self.export = None
        self.relative = None
        self.cell_area = None
        self.title = title
        self.iv_stability_processors = None
        self.fig = None
        self.colours = None
        self.first_trace = True

    def ready_plot(self, iv_stability_processors: dict[str, IVStabilityDataProcessor], options: PlotterOptions):
        self.fig = four_subplots_prepper(subplots_titles=("Short-Circuit Current", "Open Circuit Voltage", "Fill Factor", "Maximum Power"))

        self.fig.update_layout(
            title={'text': self.title},
            legend_title=options.get_option(label="legend_title"),
        )
        self.iv_stability_processors = iv_stability_processors

        self.options = options

        # Default colourscale (matches ScatterDataPlotter behaviour)
        if not options.has_options('colourscale'):
            options.add_option(label='colourscale', value=plotly.colors.qualitative.Plotly)

        # Colours can be manually set via options['colours'] (same override logic as ScatterDataPlotter)
        self.colours = options.get_option(label="colours") or {}

        self.cell_area = options.get_option(label="cell_area")
        self.relative = options.get_option(label="relative")
        self.export = options.get_option(label="export")
        self.log_time = options.get_option(label="log_time")

    # FIXME: These are options, but also help process the data
    def draw_plot(self):
        # Grab the observable names for Isc, Voc, FF and eff from the data
        observables, rowcols = self._get_observables_from_options()

        # Do le plot
        counter = 0
        for label in self.iv_stability_processors:
            self.iv_stability_processors[label].validate_observables(*observables.values())
            c_times, currents = self.iv_stability_processors[label].get_data(observables['isc'])
            v_times, voltages = self.iv_stability_processors[label].get_data(observables['voc'])
            ff_times, fill_factors = self.iv_stability_processors[label].get_data(observables['fill_factor'])
            mpp_times, max_powers = self.iv_stability_processors[label].get_data(observables['mpp_power'])

            # Check for assigned colour or use colourscale
            if label in self.colours and self.colours[label] is not None:
                current_colour = self.colours[label]
            else:
                current_colour = get_plotly_colour(self.options.get_option("colourscale"), counter)

            if self.cell_area != 0.0:
                currents = [c / ( self.cell_area / 100) for c in currents]
                max_powers = [mpp / ( self.cell_area / 100) for mpp in max_powers]
                self.fig['layout']['yaxis']['title'] = '$I_{sc} ~(A / cm^2)$'
                self.fig['layout']['yaxis4']['title'] = '$P_{max} ~(W / cm^2)$'

            if self.relative:
                currents = [c/currents[0] for c in currents]
                voltages = [v/voltages[0] for v in voltages]
                fill_factors = [ff/fill_factors[0] for ff in fill_factors]
                max_powers = [mpp/max_powers[0] for mpp in max_powers]
                self.fig['layout']['yaxis']['title'] = '$I_{sc}/I_{sc, 0} ~(dimensionless)$'
                self.fig['layout']['yaxis2']['title'] = '$V_{oc}/V_{oc, 0} ~(dimensionless)$'
                self.fig['layout']['yaxis3']['title'] = '$Rel. Fill~factor ~(dimensionless)$'
                self.fig['layout']['yaxis4']['title'] = '$P_{max}/P_{max, 0} ~(dimensionless)$'

            # Currently doing this the dumb way, honestly there is a lot of code dupe here so I will explain what I need
            # I should use the observable list to build a dictionary containing the times, values etc
            # Then looping through that, using the helpers, should do the trick and massively reduce the code dupe

            # Go through the observables and add the bands
            if self.options.has_options('draw ci') and self.options.get_option('draw ci'):
                for item in observables:
                    item_ci_key = observables[item] + "_ci"
                    item_ci_value = self.iv_stability_processors[label].get_data(item_ci_key)

                    # If relative, normalise the ci bounds to the first value of the observable
                    if self.relative:
                        # get first value of the observable
                        norm = self.iv_stability_processors[label].get_data(observables[item])[1][0]

                        # Normalise and repack the ci_value tuple
                        ci_low = [val/norm for val in item_ci_value[1]]
                        ci_high = [val/norm for val in item_ci_value[2]]
                        item_ci_value = (item_ci_value[0], ci_low, ci_high)

                    if item_ci_value is not None:
                        self._draw_bands(
                            x=item_ci_value[0],
                            y_low=item_ci_value[1],
                            y_high=item_ci_value[2],
                            label=label,
                            colour=current_colour,
                            row=rowcols[item][0],
                            col=rowcols[item][1]
                        )

            # Draw the traces
            self._draw_trace(x=c_times, y=currents, label=label, colour=current_colour, row=1, col=1)
            self._draw_trace(x=v_times, y=voltages, label=label, colour=current_colour, row=1, col=2)
            self._draw_trace(x=ff_times, y=fill_factors, label=label, colour=current_colour, row=2, col=1)
            self._draw_trace(x=mpp_times, y=max_powers, label=label, colour=current_colour, row=2, col=2)
            self.first_trace = True # Hacky but okay

            self.fig.update_layout(margin=dict(l=0, r=0, t=50, b=0),
                              xaxis=dict(title=dict(standoff=10)),
                              yaxis=dict(title=dict(standoff=10)))
            counter += 1
            if self.export:
                rows_time = []
                rows_obs = []
                rows_val = []

                for obs_name, (t, y) in {
                    "isc": (c_times, currents),
                    "voc": (v_times, voltages),
                    "fill_factor": (ff_times, fill_factors),
                    "mpp_power": (mpp_times, max_powers),
                }.items():
                    rows_time.extend(t)
                    rows_obs.extend([obs_name] * len(t))
                    rows_val.extend(y)

                export_to_csv(
                    filename=f"position_{counter}_stability.csv",
                    list_of_lists=[rows_time, rows_obs, rows_val],
                    header=["time (hrs)", "observable", "value"],
                )
            if self.log_time:
                for i in range(1, 3):
                    for j in range(1, 3):
                        self.fig.update_xaxes(type="log", row=i, col=j)

        self.fig.show(config=get_svg_config())

    def _get_observables_from_options(self):
        # Grab the observable names and rowcols for Isc, Voc, FF and eff from the data
        observables = {}
        observable_list = ['isc', 'voc', 'fill_factor', 'mpp_power']
        for item in observable_list:
            observables[item] = self.options.get_option(item)

        rowcols = {
            'isc': (1, 1),
            'voc': (1, 2),
            'fill_factor': (2, 1),
            'mpp_power': (2, 2)
        }

        return observables, rowcols

    def _draw_trace(self, x, y, label, colour, row, col):
        self.fig.add_trace(
            go.Scatter(
                x=x,
                y=y,
                legendgroup=label,
                name=label,
                marker=dict(color=colour),
                line=dict(color=colour),
                showlegend=self.first_trace
            ),
            row=row, col=col
        )
        if self.first_trace:
            self.first_trace = False

    def _draw_bands(self, x, y_low, y_high, label, colour, row=None, col=None):
        fill_color = get_band_colour_from_trace_colour(colour)

        self.fig.add_trace(
            go.Scatter(
                x=x,
                y=y_high,
                mode="lines",
                line=dict(width=0),
                legendgroup=label,
                showlegend=False,
                hoverinfo="skip"
            ),
            row=row, col=col
        )

        self.fig.add_trace(
            go.Scatter(
                x=x,
                y=y_low,
                mode="lines",
                line=dict(width=0),
                fill="tonexty",
                fillcolor=fill_color,
                legendgroup=label,
                showlegend=False,
                hoverinfo="skip"
            ),
            row=row, col=col
        )