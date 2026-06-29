from data.baseline_samples.code_1 import compute_average
def test_passing(): assert compute_average([10, 20]) == 30.0
def test_failing(): assert compute_average([10, 20, 30]) == 20.0
