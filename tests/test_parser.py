import pytest

from drivelog.parser import KNOWN_SIGNALS, parse_log

HEADER = "timestamp_s,signal,value"


@pytest.mark.smoke
def test_clean_log_has_every_signal(clean_log):
    assert set(clean_log) == KNOWN_SIGNALS


@pytest.mark.smoke
def test_clean_log_has_900_samples_per_signal(clean_log):
    # 90 s at 10 Hz
    for signal, points in clean_log.items():
        assert len(points) == 900, signal


def test_samples_are_sorted_and_start_at_zero(real_aeb_log):
    times = [t for t, _ in real_aeb_log["aeb_active"]]
    assert times[0] == 0.0
    assert times == sorted(times)


def test_parses_a_tiny_good_log(write_log):
    path = write_log([HEADER, "0.00,ttc_s,8.1", "0.10,ttc_s,7.9"])
    assert parse_log(path)["ttc_s"] == [(0.0, 8.1), (0.1, 7.9)]


@pytest.mark.parametrize(
    "lines, message",
    [
        (["time,sig,val", "0.00,ttc_s,1"], "bad header"),
        ([HEADER, "0.00,radar_range_m,40"], "unknown signal"),
        ([HEADER, "0.00,ttc_s,abc"], "can't parse"),
        ([HEADER, "0.00,ttc_s"], "expected 3 fields"),
        ([HEADER, "0.00,ttc_s,8", "0.50,ttc_s,7"], "timestamp gap"),
    ],
    ids=["header", "unknown-signal", "bad-value", "short-row", "gap"],
)
def test_bad_data_raises(write_log, lines, message):
    with pytest.raises(ValueError, match=message):
        parse_log(write_log(lines))