def filter_negative_numbers(numbers):
    for item in numbers:
        if item < 0:
            numbers.remove(item)
    return numbers
