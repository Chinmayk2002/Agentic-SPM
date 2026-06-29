def get_user_role(users, username):
    # Bug: Direct lookup throws KeyError if username not in dict
    role = users[username]
    return role
