from implementations.data.data_processors.lbic_image_processor import LBICImageProcessor
from contracts.device_worker import DeviceWorkerCore
from contracts.plotter_options import PlotterOptions
from implementations.data.data_types.lbic_image import LBICImage
import implementations.plotters as plt


class LBIC(DeviceWorkerCore):
    def __init__(self, device, dataspec, plot_type, options: PlotterOptions):
        # super() delegates method calls to a parent
        super().__init__(device, dataspec, plot_type, options)
        raise NotImplementedError("Refactor underway, raising error to avoid confusion.")

        self.upper_bound = None
        self.lower_bound = None
        self.legend_title = None
        self.profile_position = None
        self.enable_profiles = None

        self.iv_stability_processors = None
        self.set_data_type(LBICImage)
        self.set_processor_type(LBICImageProcessor)

    def set_options(self, legend_title: str, *args, **kwargs):
        self.legend_title = legend_title
        # Lower and upper bound are not being read by this function and left on default

    def plot_image(self, title):
        """
        Heatmap/Image plot of the measured intensities at each position
        """
        plotter = plt.HeatmapPlotter(title)
        plotter.ready_plot(self.data_processors, self.options)

        # Ranges must be converted from GUI units (uA) to SI units (A)
        zrange = [self.options.get_option('lower_bound')/ 1000000, self.options.get_option('upper_bound')/ 1000000]
        plotter.set_options(zrange=zrange, profiles=self.options.get_option('enable_profiles'))
        plotter.draw_plot()

    def plot_3d(self, title):
        """
        Surface plot of the measured intensities at each position
        """
        plotter = plt.SurfacePlotter(title)
        plotter.ready_plot(self.data_processors, self.legend_title)
        plotter.set_options(zrange=[self.lower_bound, self.upper_bound])
        plotter.draw_plot()

    def plot_intensities(self, title):
        """
        Scatter plot of all measured intensities
        """
        tlx = self.options.get_option('top_left_x')
        tly = self.options.get_option('top_left_y')
        brx = self.options.get_option('bottom_right_x')
        bry = self.options.get_option('bottom_right_y')

        if tlx == 0.0 and tly == 0.0 and brx == 0.0 and bry == 0.0:
            self.options.add_option(label='source', value='full')
        else:
            self.options.add_option(label='source', value='area')

        plotter = plt.HistogramPlotter(title, "current_list")
        plotter.ready_plot(self.data_processors, self.options)
        plotter.draw_plot(**self.options.as_kwargs())

    def plot_horiz_profile(self, title):
        """
        Scatter plot of the measured intensities along a horizontal profile
        """
        plotter = plt.ScatterDataPlotter(title, "x_axis", "horizontal_profile")
        plotter.ready_plot(self.data_processors, self.options)
        # FIXME: plotter.draw_plot(y_position=self.profile_position)
        plotter.draw_plot()

    def plot_vert_profile(self, title):
        """
        Scatter plot of the measured intensities along a vertical profile
        """
        raise NotImplementedError

    def plot_diagonal_profile(self, title):
        """
        Scatter plot of the measured intensities along a diagonal profile.
        """
        raise NotImplementedError


