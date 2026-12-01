"""
data_logger.py
--------------
Thread-safe CSV logger. Extended in Phase 2 to log both original
and spoofed GPS values alongside spoofing metadata.
"""

import csv
import os
import threading
from typing import Optional, TextIO

import config
from sensors.gnss_sensor  import GNSSReading
from sensors.gps_spoofer  import SpoofedReading

class DataLogger:

    def __init__(self) -> None:
        self._filepath: Optional[str]       = None
        self._file:     Optional[TextIO]     = None
        self._writer:   Optional[csv.writer] = None   # type: ignore[type-arg]
        self._lock:     threading.Lock       = threading.Lock()
        self._row_count: int                 = 0

    # ------------------------------------------------------------------

    def open(self) -> None:
        """Create the CSV file and write the header row."""
        project_root = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )
        output_dir = os.path.join(project_root, config.DATA_OUTPUT_DIR)
        os.makedirs(output_dir, exist_ok=True)

        self._filepath = os.path.join(output_dir, config.GPS_CSV_FILENAME)
        self._file = open(
            self._filepath, mode="w", newline="", encoding="utf-8"
        )
        self._writer = csv.writer(self._file, delimiter=",")
        self._writer.writerow(config.CSV_HEADERS)
        self._file.flush()

        print(f"[DataLogger] Log file opened : {self._filepath}")
        print(f"[DataLogger] Columns         : {config.CSV_HEADERS}")

    def write(self, result: SpoofedReading) -> None:
        """
        Write one row containing both original and spoofed GPS values.

        Called from the CARLA sensor callback thread via the spoofing
        pipeline, so the Lock is mandatory.

        Args:
            result: SpoofedReading produced by GPSSpoofer.process().
        """
        if self._writer is None or self._file is None:
            return

        r = result.original   # shorthand

        with self._lock:
            row = [
                f"{r.timestamp_s:.6f}",
                r.wall_clock_utc.isoformat(),
                f"{r.latitude_deg:.7f}",
                f"{r.longitude_deg:.7f}",
                f"{r.altitude_m:.3f}",
                f"{result.spoofed_lat:.7f}",
                f"{result.spoofed_lon:.7f}",
                f"{result.spoofed_alt:.3f}",
                str(result.spoofing_active),
                result.mode,
            ]
            self._writer.writerow(row)
            self._file.flush()
            self._row_count += 1

    def close(self) -> None:
        """Flush and close the file. Safe to call multiple times."""
        with self._lock:
            if self._file is not None:
                self._file.flush()
                self._file.close()
                self._file   = None
                self._writer = None
                print(
                    f"[DataLogger] Closed. "
                    f"Rows written: {self._row_count}. "
                    f"File: {self._filepath}"
                )

    # ------------------------------------------------------------------

    @property
    def row_count(self) -> int:
        return self._row_count

    @property
    def filepath(self) -> Optional[str]:
        return self._filepath
