from data.baseline_samples.code_9 import format_greeting
def test_passing(): assert format_greeting(' Alice ') == 'Hello Alice'
def test_failing(): assert format_greeting(None) == 'Hello Guest'
