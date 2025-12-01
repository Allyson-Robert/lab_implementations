from implementations.data.data_processors.scatter_data.iv_data_processor import IVScatterDataProcessor
from implementations.data.data_types.aalto_iv_data import AaltoIVData
from implementations.devices.workers.sunbrick import Sunbrick
from utils.custom_datetime import CustomDatetime
import csv
import os


class Aalto_IV(Sunbrick):
    """
         This should inherit everything from SunBrick except replace the DataType.
    """
    def __init__(self, device, fileset, plot_type, options):
        super().__init__(device, fileset, plot_type, options)
        raise NotImplementedError("Refactor underway, raising error to avoid confusion.")

        self.presentation = None
        self.time_evolved = None
        self.legend_title = None
        self.options = options
        self.options.add_option(label="experiment_datetime", value = dataspec.get_experiment_date())
        self.set_data_type(AaltoIVData)
        self.set_processor_type(IVScatterDataProcessor)

    def export_iv_data(self, *args, **kwargs):
        # Write them to a file in a default dir
        # TODO: Magic String, make this a setting/config
        current_datetime = CustomDatetime().get_current_timestamp()
        for lbl in self.data_processors:
            voltage = self.data_processors[lbl].get_data("voltage")
            current = self.data_processors[lbl].get_data("current")

            path = os.path.dirname(self.fileset.get_filepaths()[lbl])
            print(path)
            filename = rf"{path}\{current_datetime}_{lbl}_iv_data.txt"

            with open(filename, "w+", newline='') as file:
                writer = csv.writer(file)
                writer.writerows(zip(voltage, current))

            print(f"Saved {lbl} iv data to {filename}")
