from implementations.data.data_types.scatter_data.iv_scatter import IVData
from utils.file_readers.read_aalto_iv_csv import read_aalto_iv_csv
import pandas as pd
from datetime import datetime


class AaltoIVData(IVData):
    def __init__(self, label):
        super().__init__(label)
        self.raw_data = {
            "label": {"units": "N/A", "data": label},
            "datetime": None,
            "start": None,
            "stop": None,
            "step": None,
            "compliance": None,
            "search_delay": None,
            "nplc": None,
            "hold_time": None,
            "cell_area": None,
            "input_power": None,
            "segment": None,
            "isc": None,
            "jsc": None,
            "voc": None,
            "fill_factor": None,
            "efficiency": None,
            "mpp_power": None,
            "max_current": None,
            "max_voltage": None,
            "series_resistance": None,
            "forward_voltage": None,
            "forward_current": None,
            "forward_current_density": None,
            "reverse_voltage": None,
            "reverse_current": None,
            "reverse_current_density": None,
            "average_voltage": None,
            "average_current": None,
            "average_current_density": None
        }
        self._allowed_observables = self.raw_data.keys()

    def read_file(self, filepath: str) -> None:
        data_blocks = read_aalto_iv_csv(filepath)

        # Unlike most other data readers this requires significant parsing and will be recomputed each time it is opened
        self.parse_metadata_from_block(data_blocks[0])
        self.parse_dictionary_from_blocks(data_blocks[1:2])
        self.parse_measurements_from_block(data_blocks[3])

    def parse_metadata_from_block(self, block):
        """
        Parse a metadata block into self.raw_data entries with fixed structure:
        1st line: Filename
        2nd line: Comment
        3rd line: Datetime (date, time)
        """
        # --- Line 1: Filename ---
        filename_parts = block[0].split(",", 1)
        self.raw_data["filename"] = {"units": "N/A", "data": filename_parts[1].strip()}

        # --- Line 2: Comment ---
        comment_parts = block[1].split(",", 1)
        self.raw_data["comment"] = {"units": "N/A", "data": comment_parts[1].strip()}

        # --- Line 3: Datetime ---
        date_part, time_part = block[2].split(",", 1)
        dt = datetime.strptime(f"{date_part.strip()} {time_part.strip()}", "%b. %d %Y %H:%M:%S")
        self.raw_data["datetime"] = {"units": "N/A", "data": dt}

    def parse_dictionary_from_blocks(self, blocks):
        # Translate from csv keys to class_utils keys
        translation = {
            "Start / V": "start",
            "Stop / V": "stop",
            "Step / V": "step",
            "Compliance / A": "compliance",
            "Search Delay / s": "search_delay",
            "NPLC": "nplc",
            "Hold Time / s": "hold_time",
            "Cell Active Area / cm^2": "cell_area",
            "Input Power / mW cm^-2": "input_power",
            "Segment": "segment",
            "Isc / mA": "isc",
            "Jsc / mA": "jsc",
            "Voc / V": "voc",
            "Fill Factor": "fill_factor",
            "Efficiency / %": "efficiency",
            "Pmax / mW": "mpp_power",
            "Imax / mA": "max_current",
            "Vmax / V": "max_voltage",
            "Rs / ohm": "series_resistance",
        }

        # Go through all blocks
        for block in blocks:
            # And all lines
            for line in block:
                # Columns are comma separated
                parts = line.split(",")
                if len(parts) < 2:
                    raise ValueError(f"Malformed dictionary line: {line}")

                # Read all values
                key = parts[0]
                if key not in translation:
                    raise KeyError(f"Unexpected dictionary key: {key}")
                values = [v for v in parts[1:] if v]

                # Save the values
                new_data = {"units":  key.split("/")[-1] if len(key.split("/")) > 1 else " ",
                            "data": values if len(values) > 1 else values[0] if values else None}
                self.raw_data[translation[key]] = new_data

    def parse_measurements_from_block(self, block):
        # Translate from csv keys to generic keys
        translation = {
            "Voltage / V": "Voltage / V",
            "I1 / mA": "I / mA",  # Forward current
            "J1 / mA cm^-2": "J / mA",  # Forward current density
            "I2 / mA": "I / mA",  # Reverse current
            "J2 / mA cm^-2": "J / mA",  # Reverse current density
            "I / mA": "I / mA",  # Average current
            "J / mA cm^-2": "J / mA"  # Average current density
        }

        # Preprocess data table
        df_data = pd.DataFrame([row.split(",") for row in block])
        df_data.columns = df_data.iloc[0]
        df_data = df_data.drop(0).reset_index(drop=True)

        # Save data
        df_data = df_data.astype(float)

        self.raw_data["forward_voltage"] = {"units": "$Voltage (V)$", "data": df_data["Voltage / V"].tolist()}
        self.raw_data["forward_current"] = {"units": "$Current ~(mA)$", "data": df_data["I1 / mA"].tolist()}
        self.raw_data["forward_current_density"] = {"units": "$Current density ~(mA ~cm^{-2})$",
                                                    "data": df_data["J1 / mA cm^-2"].tolist()}

        self.raw_data["reverse_voltage"] = {"units": "$Voltage (V)$", "data": df_data["Voltage / V"].tolist()}
        self.raw_data["reverse_current"] = {"units": "$Current ~(mA)$", "data": df_data["I2 / mA"].tolist()}
        self.raw_data["reverse_current_density"] = {"units": "$Current density ~(mA ~cm^{-2})$",
                                                    "data": df_data["J2 / mA cm^-2"].tolist()}

        self.raw_data["average_voltage"] = {"units": "$Voltage (V)$", "data": df_data["Voltage / V"].tolist()}
        self.raw_data["average_current"] = {"units": "$Current ~(mA)$", "data": df_data["I / mA"].tolist()}
        self.raw_data["average_current_density"] = {"units": "$Current density ~(mA ~cm^{-2})$",
                                                    "data": df_data["J / mA cm^-2"].tolist()}

