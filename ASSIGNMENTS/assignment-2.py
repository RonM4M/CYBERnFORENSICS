#qn 1
'''
num=int(input("Enter a number: "))
if num == 0:
    print("Number is 0")
else:
    if num > 0:
        print("Number is positive")
    else:
        print("NUmber is negative")
print(" ")
#Qn 2
a=int(input("Enter first number: "))
b=int(input("Enter second number: "))
c=int(input("Enter third number: "))
if a > b and a > c:
    print(f"{a} is largest.")
elif b > a and b > c:
    print(f"{b} is largest.")
elif c > a and c > b:
    print(f"{c} is largest.")
else:
    print("Two or more may be equal")
print(" ")



#QN 3
marks=float(input("Enter student marks: "))
if marks > 50 and marks < 70:
    print("C grade")
elif marks > 70 and marks < 90:
    print("B grade")
elif marks > 90 and marks <= 100:
    print("A gade")
elif marks <= 50 and marks >= 0:
    print("F grade")
else:
    print("invalid marks")
print(" ")

#QN 4
year=input("Enter a year: ")
yr=int(year)
if yr > 0:
    if((yr%4 == 0 and yr%100 != 0) or (yr%400 == 0)):
        print("Leap year")
    else:
        print("Not a leap year")
else:
    print("invalid year")

print(" ")

#QN 5
age=int(input("Enter an age: "))
if age >=1 and age <=5:
    print("Toddler")
else:
    if age > 5 and age <= 12:
        print("Child")
    else:
        if age >=13 and age <= 17:
            print("Teenager")
        else:
            if age >= 18 and age <= 25:
                print("Young adult")
            else:
                if age >= 26 and age <= 64:
                    print("Mature adult")
                else:
                    if age >= 65 and age <= 84:
                        print("Senior citizen")
                    else:
                        if age >=85:
                            print("Super senior citizen")
                            
print(" ")


#QN 6
lo=input("Enter a lower range: ")
up=input("Enter an upper range: ")
num=input("Enter a number: ")
if int(num) >= int(lo) and int(num) <= int(up):
    print("Number given is within range")
else:
    print("number is not wihtin range")
print(" ")

#QN 7

u=l=d=s=0

pwd=input("Enter a suitable password. I will check if it is a strong passwor or not based on international practices for safe passwords: ")
if len(pwd) <= 8:
    print("Password requires a minimum of 8 characters.")
else:
    for ch in pwd:
        if(ch.isupper()):
            u+=1
        elif(ch.islower()):
            l+=1
        elif(ch.isdigit()):
            d+=1
        elif ch in "#@$*":
            s+=1
        elif ch.isspace():
            print("Space not allowed")
if (u==0 or l==0 or d==0 or s==0):
        print("Password is not strong")
else:
    print("Password passed the strength test.")
    
print(" ")


#QN 8 
ch="y"
while ch=="y":
    print("MENU")
    print("1.Circle")
    print("2.Rectangle")
    print("3. Triangle")
    option=int(input("Enter your option: "))
    if option == 1:
        rad = float(input("Enter radius: "))
        print(f"The area of the circle is {3.14*rad*rad}")
    elif option == 2:
        side1=float(input("Enter length of width: "))
        side2=float(input("ENter lenght of breadth: "))
        if side1 == side2:
            print(f"This is a square and its area is {side1*side2} and perimeter is {4*side2}")
        else:
            print(f"This is a recangle and its area is {side1*side2} and perimeter is {2*(side1+side2)}")
    elif option == 3:
        s1=float(input("Enter length of side 1: "))
        s2=float(input("Enter length of side 2: "))
        s3=float(input("Enter length of side 3: "))
        s=(s1+s2+s3)/2
        if ((s1+s2) > s3) and ((s2+s3) > s1) and ((s1+s3) > s2) :
            print("It can form a triangle")
            area=(s*(s-s1)*(s-s2)*(s-s3))**0.5
            print(f"Area of the triangle is {area} unit square")
        else:
            print("The lengths provided cannot form a triangle")
    ch=input("Would you like to continue(y/n): ")

print(" ")
   
#QN 9
t1=float(input("Enter length of side 1: "))
t2=float(input("Enter length of side 2: "))
t3=float(input("Enter length of side 3: "))
if ((t1+t2) > t3) and ((t2+t3) > t1) and ((t1+t3) > t2) :
    print("It can form a triangle")
    if (t1 == t2 and t1 == t3):
        print("It is an equilateral triangle")
    elif (t1 == t2 and t1 != t3) or (t2 == t3 and t2 != t1) or (t3 == t1 and t3 != t1):
        print("It is an isosceles triangle")
    elif (t1 != t2 and t1 != t3) or (t2 != t3 and t2 != t1):
        print("It is a regular triangle") 
else:
    print("The lengths provided cannot form a triangle")
print(" ")
   

#QN 10
c=input("Enter a character: ")
vowels="aeiouAEIOU"
if c.isalpha():
    if c in vowels:
        print("It is a vowel")
    else:
        print("It is a consonant")
elif c.isdigit():
    print("It is a digit")
else:
    print("It is a special character.")
print(" ")


#QN 11
n=int(input("Enter a number: "))
print(f"Multiplication table of {n}\n")
for i in range(1,11):
    print(f"{n} x {i} = {n*i}\n")

print(" ")

#QN 12

num=int(input("Enter any number: "))
sum = 0
other=num
while num > 0:
    p=num%10
    sum=sum+p
    num=num//10 
print(f"the sum of digits of {other} is {sum}")
print(" ")

#QN 13

f=int(input("Enter a non negative integer: "))
p=f
fact=1
for i in range(1,f+1):
    fact=fact*i
print(f"factorial of {p} is {fact}")

print(" ")


#QN 14

rec=int(input("Enter any number: "))
new=0
while rec > 0:
    p=rec%10
    new=new*10 + p
    rec=rec//10 
print("number in reverse is ",new)

print(" ")


#QN 15

c=0
prn=int(input("Enter any number: "))
test=prn/2
i=1
while i <= prn:
    if prn%i == 0:
        c+=1
    i+=1
if (c == 2):
    print("prime number")
else:
    print("Not prime")
    
print(" ")


#QN 16

lim1=int(input('Enter a lower range number: '))
lim2=int(input("Enter an upper range number: "))
print(f"Even numbers between {lim1} and {lim2}")
for i in range(lim1+1,lim2):
    if i%2 == 0:
        print(f"{i}\t")

print(" ")

#QN 17
print("Loop continues until you enter a negative number or an invalid character.")
while True:
    num=input("Enter your number: ")
    if (num.isdigit()):
        if int(num) > 0:
            continue
        elif int(num) == 0:
            continue
    elif (num.isalpha()):
        print("Not a number")
        continue
    elif int(num) < 0:
        break
print(" ")
     
#QN 18

for i in range(1,5):
    print("*"*i)
    
print("NUMBER PYRAMID")
n=int(input("Enter number of rows: "))
for i in range(1, n + 1):
    for j in range(1, i + 1):
        print(j, end="")
    print()

print(" ")
'''
#QN 19
n = int(input("Enter number of terms: "))
a = 0
b = 1
for i in range(n):
    print(a, end=" ")
    c = a + b
    a = b
    b = c

print(" ")
'''
#QN 20

username="SamJones"
password="Sam@23greets"
print("Enter username and password")
max = 3
at = 0
i=0
while at < max:
    us=input("Username: ")
    pd=input("Password: ")
    if((us == username) and (pd == password)):
        print("Login successful")
        exit()
    else:
        at += 1
        remaining = max - at
        if remaining > 0:
            print("Invalid username or password!")
            print("Attempts remaining:", remaining)
        else:
            print("Account locked! Maximum attempts exceeded.")
print("3 unsuccesful attempts. Account lockout")

'''