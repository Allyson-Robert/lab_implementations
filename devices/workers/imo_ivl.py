from contracts.device_worker import DeviceWorkerCore


class IMO_IVL(DeviceWorkerCore):

    def __init__(self, device, dataspec, plot_type, options):
        # super() delegates method calls to a parent
        super().__init__(device, dataspec, plot_type)
        raise NotImplementedError("Refactor underway, raising error to avoid confusion.")

        pass

    def set_options(self, x_title: str, y_title: str, legend_title: str, *args, **kwargs):
        pass

    def plot(self, title):
        """
        Show the scatter plot
        """
        pass

    def plot_distribution(self, title):
        """
        Show a histogram
        """
        pass