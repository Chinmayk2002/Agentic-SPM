from data.baseline_samples.code_12 import get_half
def test_passing(): assert get_half(4) == 2.0
def test_failing(): assert get_half(5) == 2.5
