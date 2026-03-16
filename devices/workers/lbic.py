import warnings
from implementations.data.data_processors.lbic_image_processor import LBICImageProcessor
from contracts.device_worker import DeviceWorkerCore
from contracts.plotter_options import PlotterOptions
from implementations.data.data_types.lbic_image import LBICImage
from implementations.plotters.histogram_plotter import HistogramPlotter
from implementations.plotters.heatmap_plotter import HeatmapPlotter
from implementations.plotters.scatter_data_plotter import ScatterDataPlotter
from utils.logging import decorate_class_with_logging, DEBUG_WORKER


@decorate_class_with_logging(log_level=DEBUG_WORKER)
class LBIC(DeviceWorkerCore):
    def __init__(self, device, dataspec, plot_type, options: PlotterOptions):
        # super() delegates method calls to a parent
        super().__init__(device, dataspec, plot_type, options)

        self.upper_bound = None
        self.lower_bound = None
        self.profile_position = None
        self.enable_profiles = None

        self.options = options

        self.iv_stability_processors = None #TODO: Heh?
        self.set_data_type(LBICImage)
        self.set_processor_type(LBICImageProcessor)

    def plot_raw_image(self, title):
        self.options.add_option(label="scaling", value="scaled")
        plotter = self._heatmap(title, observable=self._current_sign(), x='x_axis', y='y_axis')
        plotter.draw_plot()

    def plot_scaled_image(self, title):
        self.options.add_option(label="scaling", value="fixed")
        plotter = self._heatmap(title, observable=self._current_sign(), x='x_axis', y='y_axis')
        plotter.draw_plot()

    def plot_filtered_image(self, title):
        self.options.add_option(label="scaling", value="fixed")
        plotter = self._heatmap(title, observable='filtered_current', x='x_axis', y='y_axis')
        plotter.draw_plot()

    def plot_raw_freqs(self, title):
        self.options.add_option(label="scaling", value="scaled")
        plotter = self._heatmap(title, observable='frequency', x='kx_axis', y='ky_axis')
        plotter.draw_plot()

    def plot_scaled_freqs(self, title):
        self.options.add_option(label="scaling", value="fixed")
        plotter = self._heatmap(title, observable='frequency', x='kx_axis', y='ky_axis')
        plotter.draw_plot()

    def plot_filtered_freqs(self, title):
        self.options.add_option(label="scaling", value="fixed")
        plotter = self._heatmap(title, observable='filtered_frequency', x='kx_axis', y='ky_axis')
        plotter.draw_plot()

    # def plot_3d(self, title):
    #     """
    #     Surface plot of the measured intensities at each position
    #     """
    #     raise NotImplementedError
    #     plotter = SurfacePlotter(title)
    #     plotter.ready_plot(self.data_processors, self.legend_title)
    #     plotter.set_options(zrange=[self.lower_bound, self.upper_bound])
    #     plotter.draw_plot()

    def plot_intensities(self, title):
        """
        Scatter plot of all measured intensities
        """
        warnings.warn("Intensity plot quite slow, debug later")

        tlx = self.options.get_option('top_left_x')
        tly = self.options.get_option('top_left_y')
        brx = self.options.get_option('bottom_right_x')
        bry = self.options.get_option('bottom_right_y')

        if tlx == 0.0 and tly == 0.0 and brx == 0.0 and bry == 0.0:
            self.options.add_option(label='source', value='full')
        else:
            self.options.add_option(label='source', value='area')

        plotter = HistogramPlotter(title, f"{self._current_sign()}_list", options=self.options)
        plotter.ready_plot(self.data_processors, self.options)
        plotter.draw_plot(**self.options.as_kwargs())

    def decompose_currents(self, title):
        """
        Decompose the measured currents into Gaussian components to identify different populations. These populations
        are likely to correspond to different photoelectrical conversion properties in the sample.

        In the case of photovoltaic photographs this will hopefully detect features in the applied image or even
        regions with higher concentration of an alternate/degraded dye. This is expected to fail if the dye response
        does not sufficiently separate or if opacity values are too close to eachother leading to overlapping current
        distributions.
        """

        # Image size is currently fixe
        # Note to self: add option to choose between scaled and raw
        self.options.add_option(label="scaling", value="fixed")

        # This is a real image, so the axes are physical
        self.options.add_option(label='x_axis', value='x_axis')
        self.options.add_option(label='y_axis', value='y_axis')

        # We are showing categorical data here, so use appropriate colourmap
        self.options.add_option(label="zrange", value=[0, 6])

        # Unleash the kraken, I mean plotter
        plotter = HeatmapPlotter(title, observable="decomposed_currents", options=self.options)
        plotter.ready_plot(self.data_processors, self.options)

        plotter.draw_plot()

    def cluster_images(self, title):
        """
        Cluster the measured currents into regions with similar photoelectrical conversion properties.

        In the case of photovoltaic photographs this will hopefully detect features in the applied image or even
        regions with higher concentration of an alternate/degraded dye. This is expected to fail if the dye response
        does not sufficiently separate or if opacity values are too close to eachother leading to overlapping current
        distributions.
        """

        # Image size is currently fixe
        # Note to self: add option to choose between scaled and raw
        self.options.add_option(label="scaling", value="fixed")

        # This is a real image, so the axes are physical
        self.options.add_option(label='x_axis', value='x_axis')
        self.options.add_option(label='y_axis', value='y_axis')

        # We are showing categorical data here, so use appropriate colourmap
        self.options.update_option(label="colour_scale", value="Plotly3")
        self.options.add_option(label="zrange", value=[0, 6])

        # Unleash the kraken, I mean plotter
        plotter = HeatmapPlotter(title, observable="cluster_currents", options=self.options)
        plotter.ready_plot(self.data_processors, self.options)

        plotter.draw_plot()

    # def plot_horiz_profile(self, title):
    #     """
    #     Scatter plot of the measured intensities along a horizontal profile
    #     """
    #     raise NotImplementedError
    #     plotter = ScatterDataPlotter(title, "x_axis", "horizontal_profile")
    #     plotter.ready_plot(self.data_processors, self.options)
    #     # FIXME: plotter.draw_plot(y_position=self.profile_position)
    #     plotter.draw_plot()
    #
    # def plot_vert_profile(self, title):
    #     """
    #     Scatter plot of the measured intensities along a vertical profile
    #     """
    #     raise NotImplementedError
    #
    # def plot_diagonal_profile(self, title):
    #     """
    #     Scatter plot of the measured intensities along a diagonal profile.
    #     """
    #     raise NotImplementedError

    def _heatmap(self, title, observable, x, y):
        """
            This helper function prepared the heatmap generically, the plot functions only need to pass a few parameters
        """
        self.options.add_option(label='x_axis', value=x)
        self.options.add_option(label='y_axis', value=y)

        # Ranges must be converted from GUI units (uA) to SI units (A)
        zrange = [self.options.get_option('lower_bound')/ 1000000, self.options.get_option('upper_bound')/ 1000000]
        self.options.add_option(label="zrange", value=zrange)

        # Get the label from the dataset (very naughty, fix)
        image_name = list(self.dataset.get_labels())[0] # Assumes, hopefully correctly, that heatmaps ALWAYS only contain 1 DS
        self.options.update_option(label="legend_title", value=image_name)

        plotter = HeatmapPlotter(title, observable=observable, options=self.options)
        plotter.ready_plot(self.data_processors, self.options)

        return plotter

    def _current_sign(self):
        if self.options.get_option("positive_currents"):
            return 'positive_current'
        else:
            return 'current'