import string
import random

def generate_password(length=12, use_upper=True, use_digits=True, use_symbols=True):
    characters = list(string.ascii_lowercase)

    print("Params: ", use_upper, use_digits, use_symbols)

    if use_upper:
        characters += list(string.ascii_uppercase)
    if use_digits:
        characters += list(string.digits)
    if use_symbols:
        characters += list("!@#$%^&*()-_=+[]{};:,<.>/?")

    password = "".join(random.choice(characters) for _ in range(length))
    return password


