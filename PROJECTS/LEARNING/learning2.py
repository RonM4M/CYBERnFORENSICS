lt = [("Alice",45),("Andy",43)]
new =sorted(lt, key=lambda x:x[1])
print(new)

el=[1,2,3,4,5,6,7,8]
new = sorted(el, key = lambda x: x%2 == 0)
print(new)