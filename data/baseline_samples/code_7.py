def calculate_tax(income):
    tax_rate = 0.1
    if income > 50000:
        # Bug: redeclares local variable instead of modifying outer scale
        tax_rate = 0.2
    return income * tax_rate
