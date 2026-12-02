# If and else decide what to do based on something being true or false.

x = 21
y = 20

# Comparison operators: ==, !=, >, <, >=, <=

# Simple if
if x > y:
    print(f'{x} is greater than {y}')

# If else
if x > y:
    print(f'{x} is greater than {y}')
else:
    print(f'{y} is greater than {x}')

# elif (Python's else if)
if x > y:
    print(f'{x} is greater than {y}')
elif x == y:
    print(f'{x} is equal to {y}')
else:
    print(f'{y} is greater than {x}')

# Nested if
if x > 2:
    if x <= 10:
        print(f'{x} is greater than 2 and less than or equal to 10')

# Logical operators: and, or, not (instead of &&, ||, !)

# and
if x > 2 and x <= 10:
    print(f'{x} is greater than 2 and less than or equal to 10')

# or
if x > 2 or x <= 10:
    print(f'{x} is greater than 2 or less than or equal to 10')

# not
if not x == y:
    print(f'{x} is not equal to {y}')

# Membership operators: in, not in
numbers = [1, 2, 3, 4, 5]

if x in numbers:
    print(f'{x} is in the list')

if x not in numbers:
    print(f'{x} is not in the list')

# Identity operators: is, is not
# They check if two things are the same object. Use them for None.
city = None

if city is None:
    print('No city given')

if x is not None:
    print(f'x has a value: {x}')
