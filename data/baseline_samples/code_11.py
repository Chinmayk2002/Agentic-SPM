def check_sum_equality(a, b, expected):
    # Bug: Direct float comparison checks fail due to IEEE precision limits
    return a + b == expected
