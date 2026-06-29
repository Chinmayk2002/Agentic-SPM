from data.baseline_samples.code_8 import get_percentage
def test_passing(): assert get_percentage(5, 10) == 50.0
def test_failing(): assert get_percentage(5, 0) == 0.0
