from contracts.plotter import Plotter
from contracts.plotter_options import PlotterOptions
from contracts.plotter import Plotter
from implementations.data.data_processors.grouped_iv_stability_data_processor import GroupedIVStabilityDataProcessor
from implementations.utils.plot_preppers.four_subplots_prepper import four_subplots_prepper


class GroupedIVStabilityPlotter(Plotter):
    def __init__(self, title):
        self.title = title
        self.options = None
        self.processors = None

    def ready_plot(self, processors: dict[str, GroupedIVStabilityDataProcessor], options: PlotterOptions):
        self.fig = four_subplots_prepper(subplots_titles=("Short-Circuit Current", "Open Circuit Voltage", "Fill Factor", "Maximum Power"))

        self.fig.update_layout(
            title={'text': self.title},
            legend_title=options.get_option(label="legend_title"),
        )
        self.processors = processors

        self.options = options

        # Default colourscale (matches ScatterDataPlotter behaviour)
        if not options.has_options('colourscale'):
            options.add_option(label='colourscale', value=plotly.colors.qualitative.Plotly)

    def draw_plot(self):
        for processor in self.processors:
            processor.validate_observables('isc', 'voc', 'fill_factor', 'mpp_power')
            currents = processor.get_data('isc')["mean"]
            voltages = processor.get_data('voc')["mean"]
            fill_factors = processor.get_data('fill_factor')["mean"]
            max_powers = processor.get_data('mpp_power')["mean"]
            times = processor.get_data('time_differences')

            self.fig.add_trace(
                go.Scatter(
                    x=times,
                    y=currents,
                    legendgroup=label,
                    name=label,
                    marker=dict(color=current_colour),
                    line=dict(color=current_colour)
                ),
                row=1, col=1
            )
            self.fig.add_trace(
                go.Scatter(
                    x=times,
                    y=voltages,
                    legendgroup=label,
                    name=label,
                    showlegend=False,
                    marker=dict(color=current_colour),
                    line=dict(color=current_colour)
                ),
                row=1, col=2
            )
            self.fig.add_trace(
                go.Scatter(
                    x=times,
                    y=fill_factors,
                    legendgroup=label,
                    name=label,
                    showlegend=False,
                    marker=dict(color=current_colour),
                    line=dict(color=current_colour)
                ),
                row=2, col=1
            )
            self.fig.add_trace(
                go.Scatter(
                    x=times,
                    y=max_powers,
                    legendgroup=label,
                    name=label,
                    showlegend=False,
                    marker=dict(color=current_colour),
                    line=dict(color=current_colour)
                ),
                row=2, col=2
            )
            self.fig.update_layout(margin=dict(l=0, r=0, t=50, b=0),
                              xaxis=dict(title=dict(standoff=10)),
                              yaxis=dict(title=dict(standoff=10)))
