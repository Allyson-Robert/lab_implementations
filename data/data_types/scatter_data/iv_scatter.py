from analysis.data.data_types.data_types import DataCore
from utils.file_readers.read_table_csv import read_csv
from utils.custom_datetime import CustomDatetime
import os


class IVData(DataCore):
    def __init__(self, label):
        super().__init__()
        self.raw_data = {
            "label": {"units": "N/A", "data": label},
            "voltage": None,
            "current": None,
            # TO DO: This should be a responsability of the core but cannot be so as the core does not access the filepath
            # Note: should this be a responsability of the core? This would force the filename to contain the datetime
            "datetime": None,
        }
        self._allowed_observables = self.raw_data.keys()

    # def get_data(self, observable: str):
    #     if observable in self._allowed_observables:
    #         return self.raw_data[observable]['data']
    #     else:
    #         raise ValueError(f"IVData does not contain {observable} data")
    #
    # def get_units(self, observable: str) -> str:
    #     self.get_data(observable)
    #     return self.raw_data[observable]["units"]
    #
    # def get_allowed_observables(self):
    #     return self._allowed_observables

    def read_file(self, filepath: str):
        data = read_csv(filepath)
        if self.raw_data['voltage'] is None:
            self.raw_data['voltage'] = {"units": "$Voltage ~(V)$", "data": data[0]}
        if self.raw_data['current'] is None:
            self.raw_data['current'] = {"units": "$Current ~(I)$", "data": data[1]}
        if self.raw_data['datetime'] is None:
            self._get_datetime_from_filename(filepath)
