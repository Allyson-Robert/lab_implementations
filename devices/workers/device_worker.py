from abc import ABC, abstractmethod
from dataspec_manager.dataspec import DataSpec
from PyQt5 import QtCore
import uuid


class WorkerMeta(type(ABC), type(QtCore.QObject)):
    pass


class DeviceWorker(ABC, QtCore.QObject, metaclass=WorkerMeta):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.identifier = str(uuid.uuid4())[:4]

    @abstractmethod
    def set_data(self,  dataspec: DataSpec):
        pass

    @abstractmethod
    def set_options(self,  *args, **kwargs):
        pass

    @abstractmethod
    def run(self):
        pass

    @abstractmethod
    def set_data_type(self, data_type):
        pass

    @abstractmethod
    def set_processor_type(self, processor_type):
        pass


class DeviceWorkerCore(DeviceWorker):
    finished = QtCore.pyqtSignal()
    progress = QtCore.pyqtSignal(int)

    def __init__(self, device, dataspec, plot_type):
        super().__init__()

        self.device = device
        self.dataspec = dataspec
        self.plot_type = plot_type

        self.data_processors = None

        self.processor_type = None
        self.data_type = None

        self.options = None

    @abstractmethod
    def set_options(self, *args, **kwargs):
        pass

    def set_data_type(self, data_type):
        self.data_type = data_type

    def set_processor_type(self, processor_type):
        self.processor_type = processor_type

    def set_data(self, dataspec: DataSpec):
        # CHECK: Check that data and processor types have been set
        # Initialise an empty dict and get the required filepaths
        self.data_processors = {}
        filepaths = dataspec.get_filepaths()

        # Copy colours
        self.options.add_option("colours", value = self.dataspec.get_all_colours())

        # Progress housekeeping
        nr_of_files = len(filepaths)
        counter = 0

        # Read the data and instantiate a processor for each file
        for key in filepaths:
            data = self.data_type(key)
            data.read_file(filepaths[key])
            self.data_processors[key] = self.processor_type(data)

            # Emit progress signal
            counter += 1
            self.progress.emit(int(100*counter/nr_of_files))

    def run(self):
        # Pass the options
        self.set_options(self.options)

        # Set the data
        self.set_data(self.dataspec)

        # Grab the correct plot and execute it, including uuid in the title
        title = f"{self.dataspec.get_name()} (run {self.identifier})"
        plot_type = getattr(self, self.plot_type)
        plot_type(title=title)
        self.finished.emit()
