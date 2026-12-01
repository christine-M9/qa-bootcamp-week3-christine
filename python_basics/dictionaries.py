# A dictionary is a collection of key and value pairs. It can be changed and has no duplicate keys.
# It is like an object in TypeScript.

# Create a dict
person = {
    'first_name': 'Christine',
    'last_name': 'Juma',
    'age': 27
}

# Use the constructor
person2 = dict(first_name='James', city='Nairobi')
print(person2)

# Get a value
print(person['first_name'])
print(person.get('last_name'))

# .get returns None when the key is missing. Square brackets would crash with a KeyError.
print(person.get('city'))
print(person.get('city', 'Nairobi'))

# Add a key and value
person['phone'] = '0712 345 678'

# Get the keys
print(person.keys())

# Get the items (key and value pairs)
print(person.items())

# Copy a dict
person3 = person.copy()
person3['city'] = 'Nairobi'
print(person3)

# Remove items
del person['age']
person.pop('phone')
print(person)

# Clear the dict
person.clear()
print(person)

# Get the length
print(len(person3))

# List of dicts
people = [
    {'name': 'Christine', 'age': 27},
    {'name': 'James', 'age': 31}
]

print(people[1]['name'])
