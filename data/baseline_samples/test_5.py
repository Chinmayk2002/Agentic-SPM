from data.baseline_samples.code_5 import get_user_role
def test_passing(): assert get_user_role({'alice': 'admin'}, 'alice') == 'admin'
def test_failing(): assert get_user_role({'alice': 'admin'}, 'bob') == 'guest'
