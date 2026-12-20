import pathlib
import time
import hashlib
import random
import sys


def typewriter(text,delay=0.1):
    for char in text:
        print(char,end="",flush=True)
        time.sleep(delay)
    print()

typewriter("Enter some text to store into source.txt file: ")
sample_text = input()
random_number = random.randint(1,5)

try:
    with open("source.txt","w",encoding="utf-8") as f:
        f.write(sample_text)
except FileNotFoundError as e:
    print(e)

time.sleep(4)
typewriter("Completed writing to source.txt")
print()
typewriter("writing your text to a backup file.")
time.sleep(5)
try:
    with open("backup_a.txt","w") as g:
        g.write(sample_text)
except FileNotFoundError as e:
    print(e)
typewriter("BACKUP A saved!!")

print()

typewriter("Writing to a second backup file")
try:
    with open("backup_b.txt","w") as h:
        h.write(sample_text)
        if random_number == 4:
            h.write("\nFWIOFN23429RF42N")
except FileNotFoundError as e:
    print(e)


time.sleep(5)
if random_number == 4:
    typewriter("It seems some other content might have been added to the second backup.")
else:
    typewriter("BACKUP B saved!!")
    print("Both backups saved properly")
    print("\nMERRY CHRISTMAS")
    sys.exit()    
print()



def check_hash():
    try:
        with open("source.txt","rb") as fi:
            h1 = hashlib.sha256((fi.read())).hexdigest()
            typewriter("Source file has a hash of: ")
            print(f"\t{h1}")
    
        with open("backup_a.txt","rb") as fi:
            h2 = hashlib.sha256((fi.read())).hexdigest()
            typewriter("Backup A has a hash of: ")
            print(f"\t{h2}")
    
        with open("backup_b.txt","rb") as fi:
            h3 = hashlib.sha256((fi.read())).hexdigest()
            typewriter("Backup B file has a hash of: ")
            print(f"\t{h3}")
    except FileNotFoundError as e:
        print(e)    
    typewriter("\nSUMMARY")
    if (h1 == h2):
        typewriter("Backup A has been saved properly")
    else:
        typewriter("Wow. It seems even backup has not been saved properly")
        typewriter(f"hash of source.txt: {h}\nhash of backup_a.txt: {h2}")
    if(h2 == h3):
        typewriter("Backup B has been saved properly")
    else:
        typewriter("Backup B has some added data")
        typewriter(f"hash of source.txt: {h1}\nhash of backup_b.txt: {h3}")
        typewriter("The tech team will handle this. Report it(yes/no): ")
        tech_team_response = input()
        if (tech_team_response in "yesYESYesyES"):
            typewriter("Thank you.Incident reported.")
            typewriter("MERRY CHRISTMAS")
        else:
            typewriter("You have compromised the integrity of your data by not reporting it.")
            typewriter("MERRY CHRISTMAS.")
            
    
typewriter("1.Check it out using hash values.")
typewriter("2.Exit program")
typewriter("Enter your option: ")
choice = int(input())
if choice == 1:
    print()
    check_hash()
elif choice == 2:
    print("MERRY CHRISTMAS")
    sys.exit()
    