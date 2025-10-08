from analysis.data.data_types.data_types import DataCore
from utils.file_readers.read_table_csv import read_csv
from utils.custom_datetime import CustomDatetime
import os


class AaltoEQEScatter(DataCore):
    def __init__(self, label):
        super().__init__()
        self.raw_data = {
            "label": {"units": "N/A", "data": label},
            "wavelength": None,
            "efficiency": None,
            "DSig": None,
            "MSig": None,
            "Mcorr": None,
            "datetime": None,
        }
        self._allowed_observables = self.raw_data.keys()

    # TODO: Add proper labels to the data, because this is just to get it to work
    def read_file(self, filepath: str):
        data = read_csv(filepath)
        if self.raw_data['wavelength'] is None:
            self.raw_data['wavelength'] = {"units": "$Wavelength ~(nm)$", "data": data[0]}
        if self.raw_data['efficiency'] is None:
            self.raw_data['efficiency'] = {"units": "Quantum Efficiency ~(\%)$", "data": data[1]}
        if self.raw_data['DSig'] is None:
            self.raw_data['DSig'] = {"units": "Unknown ~(a.u.)$", "data": data[2]}
        if self.raw_data['MSig'] is None:
            self.raw_data['MSig'] = {"units": "$Unknown ~(a.u.)$", "data": data[3]}
        if self.raw_data['Mcorr'] is None:
            self.raw_data['Mcorr'] = {"units": "$Unknown ~(a.u.)$", "data": data[4]}
        if self.raw_data['datetime'] is None:
            self._get_datetime_from_filename(filepath)

    # Explicitly overload the DateTime reader
    def _get_datetime_from_filename(self, filepath: str) -> None:
        """
        Extracts a datetime from filenames using the compact format YYMMDD-HHMM.
        Example: 'QE 250812-1332 IXYS-UV1' → 2025-08-12 13:32:00
        """
        filename = os.path.basename(filepath)

        sanitizer = CustomDatetime(
            date_pattern=r"(\d{2})(\d{2})(\d{2})",  # YY MM DD
            time_pattern=r"(\d{2})(\d{2})"  # HH MM
        )

        self.raw_data["datetime"] = {
            "units": None,
            "data": sanitizer.create_datetime_from_string(filename)
        }
