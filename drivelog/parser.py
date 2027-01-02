"""Read a long-format drive log CSV into per-signal time series."""
import csv
from pathlib import Path

KNOWN_SIGNALS = {
    "vehicle_speed_mps",
    "ttc_s",
    "aeb_active",
    "ldw_active",
    "brake_pressure_bar",
}
HEADER = ["timestamp_s", "signal", "value"]
MAX_GAP_S = 0.15  # samples are 0.1 s apart; anything wider is a dropout


def parse_log(path):
    """Return {signal: [(t, value), ...]} sorted by time.

    Raises ValueError on bad data: wrong header, unknown signal,
    a value that won't parse, or a gap in timestamps.
    """
    series = {name: [] for name in KNOWN_SIGNALS}
    with Path(path).open(newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header != HEADER:
            raise ValueError(f"bad header: {header}")
        for line_no, row in enumerate(reader, start=2):
            if len(row) != 3:
                raise ValueError(f"line {line_no}: expected 3 fields, got {len(row)}")
            t_text, signal, v_text = row
            if signal not in KNOWN_SIGNALS:
                raise ValueError(f"line {line_no}: unknown signal {signal!r}")
            try:
                t, value = float(t_text), float(v_text)
            except ValueError:
                raise ValueError(f"line {line_no}: can't parse {row}") from None
            series[signal].append((t, value))

    times = sorted({t for points in series.values() for t, _ in points})
    for prev, cur in zip(times, times[1:]):
        if cur - prev > MAX_GAP_S:
            raise ValueError(f"timestamp gap from {prev:.2f} s to {cur:.2f} s")
    for points in series.values():
        points.sort()
    return series