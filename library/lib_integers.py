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
    if max_value < 10:
        # Single digits can't borrow (a >= b means a's units >= b's units),
        # so Bronze uses a bigger first number instead: 5-9 take away 1-4.
        return (random_integer(5, 9), random_integer(1, 4))
    while True:
        a = random_integer(min_value, max_value)
        b = random_integer(min_value, max_value)
        if a >= b and (a % 10) < (b % 10):  # Check for borrow in the units place
            return (a, b)

def generate_int_multiplication_no_carry(min_value, max_value):
    """Generate a random multiplication problem without carry."""
    while True:
        a = random_integer(min_value, max_value)
        b = random_integer(min_value, max_value)
        if (a % 10) * (b % 10) < 10:  # Check for no carry in the units place
            return (a, b)

def generate_int_multiplication_with_carry(min_value, max_value):
    """Generate a random multiplication problem with carry."""
    while True:
        a = random_integer(min_value, max_value)
        b = random_integer(min_value, max_value)
        if (a % 10) * (b % 10) >= 10:  # Check for carry in the units place
            return (a, b)

def generate_int_division_no_remainder(min_value, max_value):
    """Generate a random division problem that divides exactly.

    The divisor and the quotient are both in the difficulty range,
    so each question is the inverse of a multiplication at that level.
    """
    divisor = random_integer(min_value, max_value)
    quotient = random_integer(min_value, max_value)
    return (divisor * quotient, divisor)

def generate_int_division_with_remainder(min_value, max_value):
    """Generate a random division problem that leaves a remainder."""
    divisor = random_integer(max(min_value, 2), max_value)  # divisor 1 never leaves a remainder
    quotient = random_integer(min_value, max_value)
    remainder = random_integer(1, divisor - 1)
    return (divisor * quotient + remainder, divisor)
