def add_item(item, list_items=[]):
    # Bug: Using mutable default argument accumulates values across calls
    list_items.append(item)
    return list_items
