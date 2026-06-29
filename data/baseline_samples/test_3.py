from data.baseline_samples.code_3 import filter_negative_numbers
def test_passing(): assert filter_negative_numbers([1, 2, 3]) == [1, 2, 3]
def test_failing(): assert filter_negative_numbers([1, -2, -3, 4]) == [1, 4]
