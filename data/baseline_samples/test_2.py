from data.baseline_samples.code_2 import is_eligible_for_discount
def test_passing(): assert is_eligible_for_discount(18, True) is True
def test_failing(): assert is_eligible_for_discount(65, False) is True
