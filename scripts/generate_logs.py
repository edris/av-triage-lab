"""Write three synthetic ADAS drive logs for drivelog's tests."""
import csv
import random
from pathlib import Path

RATE_HZ = 10
DURATION_S = 90
OUT_DIR = Path(__file__).resolve().parent.parent / "tests" / "data"


def base_sample(t, rng):
    """Normal highway driving at about 30 m/s with no lead car."""
    return {
        "vehicle_speed_mps": 30.0 + rng.gauss(0, 0.2),
        "ttc_s": 99.0,
        "aeb_active": 0,
        "ldw_active": 0,
        "brake_pressure_bar": 0.0,
    }


def clean(t, s):
    # One lane-departure warning from 40.0 s to 41.5 s.
    if 40.0 <= t < 41.5:
        s["ldw_active"] = 1


def real_aeb(t, s):
    # Lead car appears at 45 s and brakes hard; TTC falls from 8 s to 1 s.
    if 45.0 <= t < 53.0:
        s["ttc_s"] = max(1.0, 8.0 - (t - 45.0))
    # AEB fires once TTC is under 2 s, and the brakes respond 0.1 s later.
    if 52.0 <= t < 55.0:
        s["aeb_active"] = 1
    if 52.1 <= t < 56.0:
        s["brake_pressure_bar"] = 80.0
    if t >= 52.1:
        s["vehicle_speed_mps"] = max(0.0, 30.0 - 8.0 * (t - 52.1))


def false_aeb(t, s):
    # Planted bug: AEB fires on an open road (TTC stays 99).
    if 60.0 <= t < 60.8:
        s["aeb_active"] = 1


SCENARIOS = {"clean.csv": clean, "real_aeb.csv": real_aeb, "false_aeb.csv": false_aeb}


def write_log(name, scenario, seed=42):
    rng = random.Random(seed)  # fixed seed: same file every run
    path = OUT_DIR / name
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["timestamp_s", "signal", "value"])
        for i in range(DURATION_S * RATE_HZ):
            t = round(i / RATE_HZ, 2)
            s = base_sample(t, rng)
            scenario(t, s)
            for signal, value in s.items():
                w.writerow([f"{t:.2f}", signal, round(value, 3)])
    return path


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, scenario in SCENARIOS.items():
        print("wrote", write_log(name, scenario))