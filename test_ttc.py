from ttc import ttc

def test_ttc():
    assert ttc(20, 10) == 2

def test_not_closing():
    assert ttc(20, 0) == float("inf")