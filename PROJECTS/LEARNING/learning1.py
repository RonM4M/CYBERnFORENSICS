
import math
marks_l= []
sum=0
for i in range(10):
    marks = float(input(f"Enter student {i+1} marks: "))
    marks_l.append(marks)
    sum+=marks
print("The list of marks of student is as follows: ",marks_l)
print("Highest score is:",max(marks_l))
print("Lowest score is:",min(marks_l))
avg = sum/10
print("Average score of class is ",avg)

for i in range(10):
    if marks_l[i] >= avg:
        print(f"student {i+1} scored above average with a score of {marks_l[i]}")
desc_marks = sorted(marks_l,reverse=True)
print("The descending sorted list of marks is as follows: ",desc_marks)