from data.baseline_samples.code_6 import find_first_match
def test_passing(): assert find_first_match([10, 20, 30], 20) == 1
def test_failing(): assert find_first_match([10, 20, 30], 30) == 2
