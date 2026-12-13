# to calculate factorial
def factorial(n):
    fact = 1
    for i in range(1, n + 1):
        fact *= i
    return fact


#to check even or odd
def check_even(n):
    if n % 2 == 0:
        return "Even"
    else:
        return "Odd"


#to find the largest number
def largest(a, b, c):
    return max(a, b, c)