from data.baseline_samples.code_4 import get_initials
def test_passing(): assert get_initials('John Doe') == 'JD'
def test_failing(): assert get_initials('John') == 'J'
