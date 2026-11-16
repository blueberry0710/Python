#Lists are the enclosed( [] ) collection of elements.Lists are mutable(capable of changing).Lists can contain elements of different data types.
#It follows indexing i.e. address of the data starts from 0 1 2 ..... or if we start from the end the addressing would be -1 -2 -3 .....

m1=[7,"Thala",7.77,True,7+10j]
print(type(m1))
print(m1[2])
print(m1[0:3])
print(m1[-2])
print(m1[-3:-1])

#Modifying a lists

#Changing a value at nth index

m1[2]=7.10
print(m1)

#Deleting/Poping the nth element

m1.pop(2)
print(m1)

#Adding a new element at the end of the list

m1.append(7.77)
print(m1)

#Adding a new element at a specific index

m1.insert(3,"csk")
print(m1)

#Reversing the list

m1.reverse()
print(m1)

#Sorting the list

m7=["Dhruv","Netherlands","Germany","Guava","Hockey","CyberSecurity"]

m7.sort()
print(m1)

#Concatenating the list

print(m1+m7)

#Repeating elements

print(m1*4)