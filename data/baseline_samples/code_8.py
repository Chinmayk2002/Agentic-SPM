def get_percentage(count, total):
    # Bug: No guard for zero total division
    value = (count / total) * 100
    return value
