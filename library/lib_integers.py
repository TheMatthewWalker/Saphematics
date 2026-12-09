import random

difficulty_levels = {
    "1": [1, 9],
    "2": [10, 99],
    "3": [100, 999]
}

def random_integer(min_value, max_value):
    """Generate a random integer between min_value and max_value (inclusive)."""
    return random.randint(min_value, max_value)

def random_float(min_value, max_value, precision=2):
    """Generate a random float between min_value and max_value."""
    return round(random.uniform(min_value, max_value), precision)

def generate_int_addition_no_carry(min_value, max_value):
    """Generate a random addition problem without carry."""
    while True:
        a = random_integer(min_value, max_value)
        b = random_integer(min_value, max_value)
        if (a % 10) + (b % 10) < 10:  # Check for no carry in the units place
            return (a, b)

def generate_int_addition_with_carry(min_value, max_value):
    """Generate a random addition problem with carry."""
    while True:
        a = random_integer(min_value, max_value)
        b = random_integer(min_value, max_value)
        if (a % 10) + (b % 10) >= 10:  # Check for carry in the units place
            return (a, b)

def generate_int_subtraction_no_borrow(min_value, max_value):
    """Generate a random subtraction problem without borrow."""
    while True:
        a = random_integer(min_value, max_value)
        b = random_integer(min_value, max_value)
        if a >= b and (a % 10) >= (b % 10):  # Check for no borrow in the units place
            return (a, b)

def generate_int_subtraction_with_borrow(min_value, max_value):
    """Generate a random subtraction problem with borrow."""
    while True:
        a = random_integer(min_value, max_value)
        b = random_integer(min_value, max_value)
        if a >= b and (a % 10) < (b % 10):  # Check for borrow in the units place
            return (a, b)