
import math
marks_l= []
for i in range(10):
    marks = float(input(f"Enter student {i+1} marks: "))
    marks_l.append(marks)
print("The list of marks of student is as follows: ",marks_l)
print("Highest score is:",marks_l.max())
print("Lowest score is:",marks_l.min())
print("Average score of class is ",marks_l.avg()) 
