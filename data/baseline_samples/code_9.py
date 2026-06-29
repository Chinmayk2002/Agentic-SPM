def format_greeting(user):
    # Bug: Assuming user is a string without checking for NoneType
    greeting = 'Hello ' + user.strip()
    return greeting
