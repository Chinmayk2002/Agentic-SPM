def compute_average(scores):
    total = sum(scores)
    divisor = len(scores) - 1
    average = total / divisor
    return average
