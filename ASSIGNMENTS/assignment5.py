'''tuples = [(1, 5), (3, 2), (4, 8), (2, 1), (5, 4)]

sorted_list = sorted(tuples, key=lambda x: x[1])

print("Original list:", tuples)
print("Sorted list:", sorted_list)


numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

# Transform numbers into their squares
squares = list(map(lambda x: x ** 2, numbers))

# Select even numbers
even_numbers = list(filter(lambda x: x % 2 == 0, numbers))

print("Original list:", numbers)
print("Squares:", squares)
print("Even numbers:", even_numbers)


def apply_function(func, numbers):
    result = []

    for num in numbers:
        result.append(func(num))

    return result
def square(x):
    return x * x

def cube(x):
    return x * x * x


numbers = [1, 2, 3, 4, 5]

print("Original list:", numbers)
print("Squares:", apply_function(square, numbers))
print("Cubes:", apply_function(cube, numbers))

numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

squares = list(map(lambda x: x ** 2, numbers))

even = list(filter(lambda x: x % 2 == 0, numbers))

print("Original list:", numbers)
print("Squares:", squares)
print("Even numbers:", even)

def apply_function(func, numbers):
    result = []
    for num in numbers:
        result.append(func(num))

    return result

def square(x):
    return x * x


def cube(x):
    return x * x * x

numbers = [1, 2, 3, 4, 5]
print("Original list:", numbers)
print("Squares:", apply_function(square, numbers))
print("Cubes:", apply_function(cube, numbers))


def apply_function(func, numbers):
    result = []
    for num in numbers:
        result.append(func(num))
    return result

def square(x):
    return x * x

def cube(x):
    return x * x * x

numbers = [1, 2, 3, 4, 5]
print("Original list:", numbers)
print("Squares:", apply_function(square, numbers))
print("Cubes:", apply_function(cube, numbers))
'''

def count_words(text):
    words = text.split()
    return len(words)

def longest_word(text):
    words = text.split()
    if len(words) == 0:
        return "No words found"

    return max(words, key=len)

def unique_words(text):
    words = text.split()
    unique = []
    for word in words:
        if word.lower() not in [w.lower() for w in unique]:
            unique.append(word)

    return unique

text = input("Enter a sentence: ")
print("Total words:", count_words(text))
print("Longest word:", longest_word(text))
print("Unique words:", unique_words(text))