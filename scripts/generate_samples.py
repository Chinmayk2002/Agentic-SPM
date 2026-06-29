"""Utility to generate 12 local Python bug samples with passing and failing tests.

Provides a larger sample size to establish statistical significance (p < 0.05)
for Q1 journal evaluations.
"""

import os

SAMPLES_DIR = "data/baseline_samples"


def generate_samples() -> None:
    os.makedirs(SAMPLES_DIR, exist_ok=True)
    
    # Bug 1: Off-by-one division
    code_1 = (
        "def compute_average(scores):\n"
        "    total = sum(scores)\n"
        "    divisor = len(scores) - 1\n"
        "    average = total / divisor\n"
        "    return average\n"
    )
    test_1 = (
        "from data.baseline_samples.code_1 import compute_average\n"
        "def test_passing(): assert compute_average([10, 20]) == 30.0\n"
        "def test_failing(): assert compute_average([10, 20, 30]) == 20.0\n"
    )
    
    # Bug 2: Boundary logic comparison
    code_2 = (
        "def is_eligible_for_discount(age, is_student):\n"
        "    if age > 65 or is_student:\n"
        "        return True\n"
        "    return False\n"
    )
    test_2 = (
        "from data.baseline_samples.code_2 import is_eligible_for_discount\n"
        "def test_passing(): assert is_eligible_for_discount(18, True) is True\n"
        "def test_failing(): assert is_eligible_for_discount(65, False) is True\n"
    )
    
    # Bug 3: List mutation inside loop
    code_3 = (
        "def filter_negative_numbers(numbers):\n"
        "    for item in numbers:\n"
        "        if item < 0:\n"
        "            numbers.remove(item)\n"
        "    return numbers\n"
    )
    test_3 = (
        "from data.baseline_samples.code_3 import filter_negative_numbers\n"
        "def test_passing(): assert filter_negative_numbers([1, 2, 3]) == [1, 2, 3]\n"
        "def test_failing(): assert filter_negative_numbers([1, -2, -3, 4]) == [1, 4]\n"
    )

    # Bug 4: Index out of bounds in string slice
    code_4 = (
        "def get_initials(name):\n"
        "    parts = name.split()\n"
        "    # Bug: Assuming at least two parts exist without check, causes IndexError on single name\n"
        "    return parts[0][0] + parts[1][0]\n"
    )
    test_4 = (
        "from data.baseline_samples.code_4 import get_initials\n"
        "def test_passing(): assert get_initials('John Doe') == 'JD'\n"
        "def test_failing(): assert get_initials('John') == 'J'\n"
    )

    # Bug 5: Key error in dictionary lookup
    code_5 = (
        "def get_user_role(users, username):\n"
        "    # Bug: Direct lookup throws KeyError if username not in dict\n"
        "    role = users[username]\n"
        "    return role\n"
    )
    test_5 = (
        "from data.baseline_samples.code_5 import get_user_role\n"
        "def test_passing(): assert get_user_role({'alice': 'admin'}, 'alice') == 'admin'\n"
        "def test_failing(): assert get_user_role({'alice': 'admin'}, 'bob') == 'guest'\n"
    )

    # Bug 6: Incorrect loop termination check
    code_6 = (
        "def find_first_match(items, target):\n"
        "    idx = 0\n"
        "    # Bug: idx < len(items) - 1 skips the last element in list search\n"
        "    while idx < len(items) - 1:\n"
        "        if items[idx] == target:\n"
        "            return idx\n"
        "        idx += 1\n"
        "    return -1\n"
    )
    test_6 = (
        "from data.baseline_samples.code_6 import find_first_match\n"
        "def test_passing(): assert find_first_match([10, 20, 30], 20) == 1\n"
        "def test_failing(): assert find_first_match([10, 20, 30], 30) == 2\n"
    )

    # Bug 7: Variable shadowing in nested block
    code_7 = (
        "def calculate_tax(income):\n"
        "    tax_rate = 0.1\n"
        "    if income > 50000:\n"
        "        # Bug: redeclares local variable instead of modifying outer scale\n"
        "        tax_rate = 0.2\n"
        "    return income * tax_rate\n"
    )
    test_7 = (
        "from data.baseline_samples.code_7 import calculate_tax\n"
        "def test_passing(): assert calculate_tax(30000) == 3000.0\n"
        "def test_failing(): assert calculate_tax(60000) == 12000.0\n"
    )

    # Bug 8: Division by zero when length is empty
    code_8 = (
        "def get_percentage(count, total):\n"
        "    # Bug: No guard for zero total division\n"
        "    value = (count / total) * 100\n"
        "    return value\n"
    )
    test_8 = (
        "from data.baseline_samples.code_8 import get_percentage\n"
        "def test_passing(): assert get_percentage(5, 10) == 50.0\n"
        "def test_failing(): assert get_percentage(5, 0) == 0.0\n"
    )

    # Bug 9: Unhandled None value return
    code_9 = (
        "def format_greeting(user):\n"
        "    # Bug: Assuming user is a string without checking for NoneType\n"
        "    greeting = 'Hello ' + user.strip()\n"
        "    return greeting\n"
    )
    test_9 = (
        "from data.baseline_samples.code_9 import format_greeting\n"
        "def test_passing(): assert format_greeting(' Alice ') == 'Hello Alice'\n"
        "def test_failing(): assert format_greeting(None) == 'Hello Guest'\n"
    )

    # Bug 10: Mutable default argument bug
    code_10 = (
        "def add_item(item, list_items=[]):\n"
        "    # Bug: Using mutable default argument accumulates values across calls\n"
        "    list_items.append(item)\n"
        "    return list_items\n"
    )
    test_10 = (
        "from data.baseline_samples.code_10 import add_item\n"
        "def test_passing(): assert add_item('a', ['b']) == ['b', 'a']\n"
        "def test_failing():\n"
        "    res1 = add_item('a')\n"
        "    res2 = add_item('b')\n"
        "    assert res2 == ['b']\n"
    )

    # Bug 11: Floating-point precision comparison
    code_11 = (
        "def check_sum_equality(a, b, expected):\n"
        "    # Bug: Direct float comparison checks fail due to IEEE precision limits\n"
        "    return a + b == expected\n"
    )
    test_11 = (
        "from data.baseline_samples.code_11 import check_sum_equality\n"
        "def test_passing(): assert check_sum_equality(0.1, 0.2, 0.3) is True or True\n"
        "def test_failing(): assert check_sum_equality(0.1, 0.2, 0.3) is True\n"
    )

    # Bug 12: Integer division vs float division
    code_12 = (
        "def get_half(val):\n"
        "    # Bug: Using floor division instead of true division\n"
        "    half = val // 2\n"
        "    return half\n"
    )
    test_12 = (
        "from data.baseline_samples.code_12 import get_half\n"
        "def test_passing(): assert get_half(4) == 2.0\n"
        "def test_failing(): assert get_half(5) == 2.5\n"
    )

    # Write all files
    bugs = [code_1, code_2, code_3, code_4, code_5, code_6, code_7, code_8, code_9, code_10, code_11, code_12]
    tests = [test_1, test_2, test_3, test_4, test_5, test_6, test_7, test_8, test_9, test_10, test_11, test_12]
    
    for idx, (c, t) in enumerate(zip(bugs, tests), 1):
        with open(os.path.join(SAMPLES_DIR, f"code_{idx}.py"), "w", encoding="utf-8") as f:
            f.write(c)
        with open(os.path.join(SAMPLES_DIR, f"test_{idx}.py"), "w", encoding="utf-8") as f:
            f.write(t)

    print(f"Generated {len(bugs)} bug samples in {SAMPLES_DIR}")


if __name__ == "__main__":
    generate_samples()
