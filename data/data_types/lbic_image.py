from analysis.data.data_types.data_types import DataCore
from utils.file_readers.read_lbic_from_json import read_lbic_from_json


class LBICImage(DataCore):
    def __init__(self, label):
        super().__init__()
        self.raw_data = {
            "label": {"units": "N/A", "data": label},
            "x_axis": None,
            "y_axis": None,
            "current": None,
            "step_size": None
        }
        self._allowed_observables = self.raw_data.keys()

    def read_file(self, filepath: str) -> None:
        data = read_lbic_from_json(filepath)
        if self.raw_data['x_axis'] is None:
            self.raw_data['x_axis'] = {"units": "X-Position (mm)", "data": data[0]}
        if self.raw_data['y_axis'] is None:
            self.raw_data['y_axis'] = {"units": "Y-Position (mm)", "data": data[1]}
        if self.raw_data['current'] is None:
            self.raw_data['current'] = {"units": "Current (A)", "data": data[2]}
        if self.raw_data['step_size'] is None:
            self.raw_data['step_size'] = {'units': "Step Size (mm", 'data': data[3]}
