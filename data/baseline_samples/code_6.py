def find_first_match(items, target):
    idx = 0
    # Bug: idx < len(items) - 1 skips the last element in list search
    while idx < len(items) - 1:
        if items[idx] == target:
            return idx
        idx += 1
    return -1
