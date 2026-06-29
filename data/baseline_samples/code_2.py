def is_eligible_for_discount(age, is_student):
    if age > 65 or is_student:
        return True
    return False
