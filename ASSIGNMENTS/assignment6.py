'''class Employee:
    def __init__(self,emp_id,name,salary):
        self.id = emp_id
        self.name = name
        self.salary = salary  #salary per month
    
    def ann_sal(self):
        return f"Annual salay of {self.name} is {(self.salary)*12}"
e1=Employee("A1","Jerry",35000)
e2=Employee("A2","Timmy",34000)

print("Employee id: ",e1.id," Employee Name: ",e1.name,"Annual salary: ",e1.ann_sal())
print("Employee id: ",e2.id," Employee Name: ",e2.name,"Annual salary: ",e2.ann_sal())


class Animals:
    type = "Herbivores"
    def __init__(self,name,food):
        self.food=food
        self.name=name
    
    def eats(self):
        return f"{self.name} eats {self.food}"

a1=Animals("Giraffe","plants")
a2=Animals("rabbit","fruits")
print(a1.eats())
print(a2.eats())
Animals.type = "Carnivore"
print("when did a rabbit become a ",a1.type)

#FUNCTION HANDLING USERS CHOICE OF ACTION
def menu(id,obj):
    print("1.Check Balance")
    print("2.Deposit")
    print("3.Withdraw")
    opt=int(input("Enter choice: "))
    if opt == 1:
        print(obj.display_bal())
    elif opt == 2:
        deposit_amount = float(input("Enter amount to deposit: "))
        print(obj.deposit(deposit_amount))
    elif opt == 3:
        withdraw_amount = float(input("Enter amount to withdraw: "))
        print(obj.withdraw(withdraw_amount))

#CLASS HANDLING ENTIRE OBJECT OF CUSTOMER    
class BankAccount:
    def __init__(self,id,balance):
        self.__balance = balance
        self.id = id
        
    def deposit(self,dep_amt):
        self.__balance = self.__balance + dep_amt
        return f"DEPOSITED. BALANCE {self.__balance}"
        
    def withdraw(self,with_amt):
        if with_amt < self.__balance:
            self.__balance = self.__balance - with_amt
        else:
            return "INSUFFICIENT BALANCE"
        return f"WITHDRAWN. BALANCE {self.__balance}"
    
    def display_bal(self):
        return f"BALANCE: {self.__balance}"

c1=BankAccount("C101",15000)
c2=BankAccount("C102",20000)
ids={"C101":c1,"C102":c2}
id = input("Enter your id: ")
for key,val in ids.items():
    if key == id:
        print("CUSTOMER FOUND")
        print()
        menu(id,val)
 '''
 
class Students:
    def __init__(self,mark1,mark2,mark3):
         self.mark1=mark1
         self.mark2=mark2
         self.mark3=mark3
    def average(self):
         avg = self.mark1 + self.mark2 + self.mark3
         return f"Average is {avg}"
     
s1=Students(32,40,36)
print(s1.average())
