from contracts.data_types import DataCore
from implementations.utils.file_readers import read_csv


class FTIRData(DataCore):
    def __init__(self, label):
        super().__init__()
        self.raw_data = {
            "label": {"units": "N/A", "data": label},
            "wavenumber": None,
            "transmittance": None,
            "datetime": None,
        }
        self._allowed_observables = self.raw_data.keys()

    def read_file(self, filepath: str):
        data = read_csv(filepath)
        if self.raw_data['wavenumber'] is None:
            self.raw_data['wavenumber'] = {"units": "$Wavenumber ~(cm^{-1})$", "data": data[0]}
        if self.raw_data['transmittance'] is None:
            self.raw_data['transmittance'] = {"units": "$Transmittance ~(arb. units)$", "data": data[1]}
        if self.raw_data['datetime'] is None:
            self._get_datetime_from_filename(filepath)
