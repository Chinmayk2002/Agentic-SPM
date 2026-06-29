from data.baseline_samples.code_7 import calculate_tax
def test_passing(): assert calculate_tax(30000) == 3000.0
def test_failing(): assert calculate_tax(60000) == 12000.0
