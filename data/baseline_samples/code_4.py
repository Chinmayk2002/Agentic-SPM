def get_initials(name):
    parts = name.split()
    # Bug: Assuming at least two parts exist without check, causes IndexError on single name
    return parts[0][0] + parts[1][0]
