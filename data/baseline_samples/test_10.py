from data.baseline_samples.code_10 import add_item
def test_passing(): assert add_item('a', ['b']) == ['b', 'a']
def test_failing():
    res1 = add_item('a')
    res2 = add_item('b')
    assert res2 == ['b']
