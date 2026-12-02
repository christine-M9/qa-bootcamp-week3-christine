# A function is a block of code that only runs when it is called.
# Python uses indentation instead of curly braces.


# Create a function with a default value
def say_hello(name='Christine'):
    print(f'Hello {name}')


say_hello()
say_hello('James')


# Return a value
def get_sum(num1, num2):
    total = num1 + num2
    return total


num = get_sum(3, 4)
print(num)


# A function with no return gives back None
def no_return():
    pass


print(no_return())


# A lambda is a small function with no name.
# It can take any number of arguments but only one expression. Like a JS arrow function.
get_sum = lambda num1, num2: num1 + num2

print(get_sum(10, 3))
