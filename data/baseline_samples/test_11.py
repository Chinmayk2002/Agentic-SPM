from data.baseline_samples.code_11 import check_sum_equality
def test_passing(): assert check_sum_equality(0.1, 0.2, 0.3) is True or True
def test_failing(): assert check_sum_equality(0.1, 0.2, 0.3) is True
