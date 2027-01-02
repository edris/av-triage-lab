from pathlib import Path

import pytest

from drivelog.parser import parse_log

DATA = Path(__file__).parent / "data"


@pytest.fixture(scope="session")
def clean_log():
    return parse_log(DATA / "clean.csv")


@pytest.fixture(scope="session")
def real_aeb_log():
    return parse_log(DATA / "real_aeb.csv")


@pytest.fixture(scope="session")
def false_aeb_log():
    return parse_log(DATA / "false_aeb.csv")


@pytest.fixture
def write_log(tmp_path):
    """Write a tiny CSV from a list of lines and return its path."""
    def _write(lines):
        path = tmp_path / "log.csv"
        path.write_text("\n".join(lines) + "\n")
        return path
    return _write