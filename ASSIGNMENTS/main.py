# Importing the utility module
import myutils

num = int(input("Enter a number: "))
print("Factorial:", myutils.factorial(num))

num = int(input("Enter a number: "))
print("Number is:", myutils.check_even(num))

a = int(input("Enter first number: "))
b = int(input("Enter second number: "))
c = int(input("Enter third number: "))

print("Largest number:", myutils.largest(a, b, c))