'''print("question 1")
s = input("Enter a sentence: ")
print("Length of senetence is :", len(s))

if len(s) == 0:
    print("The string is empty.")
else:
    print("First character:", s[0])
    print("Last character:", s[-1])
    
print("\n")

print("question 2")
name = input("Enter your full name: ")
words = name.strip().split()
first_name = words[0]
last_name = words[-1]
print("First name:", first_name)
print("Last name:", last_name)
    
print("\n")
print("question 3")

s = input("Enter a sentence: ")
s.lower()
vowels = "aeiouAEIOU"
for v in vowels:
    count = s.count(v)
    print(v, ":", count)

print("\n")

print("question 4")
s = input("Enter a string: ")

up = lo = dig = sp = spec = 0

for ch in s:
    if ch.isupper():
        up += 1
    elif ch.islower():
        lo += 1
    elif ch.isdigit():
        dig += 1
    elif ch.isspace():
        sp += 1
    else:
        spec += 1

print("Uppercase letters:", up)
print("Lowercase letters:", lo)
print("Digits:", dig)
print("Whitespace:", sp)
print("Special characters:", spec)

print("\n")

print("question 5")
s = input("Enter a string: ")
reverse = s[::-1]
print("Reversed string:", reverse)


s = input("Enter a string: ")
reverse = ""
for ch in s:
    reverse = ch + reverse
print("Reversed string:", reverse)

print("\n")

print("question 6")
s = input("Enter a phrase: ")
reverse = s[::-1]

if s == reverse:
    print("Palindrome")
else:
    print("Not a palindrome")

print("\n")

print("question 7")
s = input("Enter a sentence: ").lower()
alphabet = "abcdefghijklmnopqrstuvwxyz"
flag = True
for ch in alphabet:
    if ch not in s:
        flag = False
        break

if flag:
    print("The sentence contains every letter of the alphabet.")
else:
    print("The sentence does not contain every letter of the alphabet")

print("\n")

print("question 8")
filename = input("Enter filename: ")

if "." in filename:
    extension = filename.split(".")
    print("File extension:", extension)
else:
    print("No extension found.")

print("\n")

print("question 9")
s = input("Enter a sentence: ")

old_word = input("Enter the word to replace: ")

new_word = input("Enter the replacement word: ")

modified = s.replace(old_word, new_word)
print("Original sentence:", s)
print("Modified sentence:", modified)

print("\n")

print("question 10")
names = input("Enter names separated by commas: ")
name_list = names.split(",")
print("Cleaned names:")
for name in name_list:
    print(name.strip())

print("\n")
    
print("question 11")
s = 0
mark = []
for i in range(5):
    marks=float(input(f"Enter marks {i+1}:"))
    s+=marks
    mark.append(marks)
m=max(mark)
mi=min(mark)
print(f"Maximum mark is {m}")
print(f"Minimum mark is {mi}")
print(f"Sum is {s}")
print(f"Average is {s/5}")

print("\n")

print("question 12")
n = int(input("Enter the number of elements: "))
numbers = []
total = 0
for i in range(n):
    num = float(input(f"Enter number {i+1}: "))
    numbers.append(num)
    total += num

avg = total/n
print("Average:", avg)
print("Numbers greater than average:")
for num in numbers:
    if num > avg:
        print(num)

print("\n")

print("question 13")
numbers = []
n = int(input("Enter number of elements: "))
for i in range(n):
    num = int(input(f"Enter element {i+1}: "))
    numbers.append(num)
unique = []
for num in numbers:
    if num not in unique:
        unique.append(num)

print("Original list:", numbers)
print("List after removing duplicates:", unique)

print("\n")

print("question 14")
names = []
n = int(input("Enter number of names: "))
for i in range(n):
    name = input(f"Enter name {i+1}: ")
    names.append(name)

ascending = sorted(names, key=str.lower)
descending = sorted(names, key=str.lower, reverse=True)

print("Ascending order:", ascending)
print("Descending order:", descending)

print("\n")
'''
print("question 15")
numbers = []

n = int(input("Enter number of elements: "))

for i in range(n):
    num = int(input(f"Enter element {i+1}: "))
    numbers.append(num)

unique = list(set(numbers))

unique.sort(reverse=True)

if len(unique) >= 2:
    print("Second largest number:", unique[1])
else:
    print("Second largest distinct number does not exist.")

print("\n")

print("question 16")
list1 = []
list2 = []

n = int(input("Enter the number of elements: "))
print("Enter elements for first list:")
for i in range(n):
    num = int(input())
    list1.append(num)

print("Enter elements for second list:")
for i in range(n):
    num = int(input())
    list2.append(num)

pairs = []
for i in range(n):
    pairs.append((list1[i], list2[i]))
print("List 1:", list1)
print("List 2:", list2)
print("Pairs:", pairs)

print("\n")

print("question 17")
temperatures = []
n = int(input("Enter number of days: "))
for i in range(n):
    temp = float(input(f"Enter temperature for day {i+1}: "))
    temperatures.append(temp)
threshold = float(input("Enter threshold temperature: "))
above = below = equal = 0

for temp in temperatures:
    if temp > threshold:
        above += 1
    elif temp < threshold:
        below += 1
    else:
        equal += 1

print("Temperatures:", temperatures)
print("Above threshold:", above)
print("Below threshold:", below)
print("Equal to threshold:", equal)

print("\n")

print("question 18")
start = int(input("Enter starting number: "))
end = int(input("Enter ending number: "))

squares = [x**2 for x in range(start, end+1) if x % 2 == 0]
print("Squares of even numbers:", squares)

print("\n")

print("question 19")
numbers = []

n = int(input("Enter number of elements: "))
for i in range(n):
    num = int(input(f"Enter element {i+1}: "))
    numbers.append(num)

k = int(input("Enter number of positions to rotate: "))
if n > 0:
    k = k % n
    rotated = numbers[-k:] + numbers[:-k]
    print("Original list:", numbers)
    print("Rotated list:", rotated)
else:
    print("List is empty.")

print("\n")

print("question 20")
inventory = []
while True:

    print("\n----- INVENTORY MENU -----")
    print("1. Add item")
    print("2. Remove item")
    print("3. Search item")
    print("4. Display inventory")
    print("5. Exit")
    choice = int(input("Enter your choice: "))
    if choice == 1:

        item = input("Enter item to add: ")
        inventory.append(item)
        print("Item added successfully.")

    elif choice == 2:
        item = input("Enter item to remove: ")
        if item in inventory:
            inventory.remove(item)
            print("Item removed successfully.")
        else:
            print("Item not found.")

    elif choice == 3:

        item = input("Enter item to search: ")
        if item in inventory:
            print("Item found in inventory.")
        else:
            print("Item not found.")

    elif choice == 4:

        print("Current inventory:")
        if len(inventory) == 0:
            print("Inventory is empty.")
        else:
            for item in inventory:
                print(item)

    elif choice == 5:

        print("Exiting inventory system.")
        break

    else:
        print("Invalid choice. Try again.")
    