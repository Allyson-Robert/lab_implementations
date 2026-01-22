from contracts.data_processors import DataProcessor
from contracts.plotter_options import PlotterOptions
from implementations.utils.plot_preppers.heatmap_prepper import heatmap_prepper, add_profiles, resize_heatmap
from contracts.plotter import Plotter
import plotly.graph_objects as go
from utils.logging import decorate_class_with_logging, DEBUG_PLOTTER

@decorate_class_with_logging(log_level=DEBUG_PLOTTER)
class CategoricalFieldPlotter(Plotter):
    """

    """
    def __init__(self, title, observable: str, options: PlotterOptions):
        # Idk just doing things for now
        self.color = None
        self.options = options
        self.observable=observable

        self.title = title
        self.image_processor = None
        self.fig = go.Figure()

    # I copy pasted again, this makes me think I am making the wrong choices
    def ready_plot(self, processor: dict[str, DataProcessor], options: PlotterOptions):
        self.fig = heatmap_prepper(self.fig)
        self.fig.update_layout(
            title={'text': self.title},
            legend_title=options.get_option("legend_title"),
        )

        # Check the processor(s), heatmaps only support one processor
        if len(processor.keys()) == 1:
            this_key = next(iter(processor))
            this_processor = processor[this_key]

            # There is only one processor and it is of the correct type
            if isinstance(this_processor, DataProcessor):
                self.image_processor = processor

                # Scale accordingly
                scaling = options.get_option("scaling")
                if scaling == "fixed":
                    image_width = 800
                elif scaling == "scaled":
                    axis_len = len(this_processor.get_data(self.options.get_option(label='y_axis')))
                    image_width = 2*axis_len
                else:
                    raise ValueError(f"Unknown scaling option {scaling} passed to HeatmapPlotter")
                self.fig = resize_heatmap(self.fig, width=image_width, height=image_width)

            else:
                raise ValueError(f"Processor dict {processor}, contains value of incorrect type "
                                 f"{type(this_processor)}, expected instance of DataProcessor")
        else:
            raise ValueError(f"Must pass exactly one processor, passed {len(processor)} processors instead")

    @abstractmethod
    def draw_plot(self):
        pass

    def make_trace(
        self,
        labels: np.ndarray,
        label_names: list[str],
        label_colors: list[str],
        x=None,
        y=None,
        name="Labels",
        colorbar_title=None,
    ):
        """
        Create a Plotly Heatmap trace for labelled images.

        Parameters
        ----------
        labels : np.ndarray (2D, int)
            Integer label image (0 .. N-1).
        label_names : list[str]
            Human-readable label names.
        label_colors : list[str]
            One color per label.
        x, y : optional
            Coordinate axes (physical units).
        name : str
            Trace name.
        colorbar_title : str or None
            Title for the colorbar (legend).

        Returns
        -------
        go.Heatmap
        """
        labels = np.asarray(labels)
        if labels.ndim != 2:
            raise ValueError("labels must be a 2D array")

        n_labels = len(label_names)
        if len(label_colors) != n_labels:
            raise ValueError("label_names and label_colors must match")

        if labels.min() < 0 or labels.max() >= n_labels:
            raise ValueError(
                "labels contain values outside defined label range"
            )

        colorscale = stepped_colorscale(label_colors)

        trace = go.Heatmap(
            z=labels,
            x=x,
            y=y,
            name=name,
            colorscale=colorscale,
            zmin=-0.5,
            zmax=n_labels - 0.5,
            zsmooth=False,
            opacity=self.opacity,
            showscale=self.show_colorbar,
            colorbar=dict(
                title=colorbar_title,
                tickmode="array",
                tickvals=list(range(n_labels)),
                ticktext=label_names,
            ),
            hovertemplate=(
                "x=%{x}<br>"
                "y=%{y}<br>"
                "label=%{z}<br>"
                "<extra></extra>"
            ),
        )

        return trace
