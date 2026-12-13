#question 1
'''
from datetime import date,time,datetime

print(datetime.now().date())
'''
#question 2

from pathlib import Path
loc = input("Enter dir or file path: ")
path=Path(loc)

if path.exists():
    print("path found")
    if path.is_dir:
        for item in path.iterdir():
            if item.is_file():
                print("file name: ",item.name)
else:
    print("path not found")

  
#question 3
