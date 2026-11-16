#A set is an unordered collection of unorderd and unindexed collection of elements enclosed with {}.
#Duplicates are not allowed in sets.

M1 = {"Dhruv",7,11}
print(M1)

#Adding a new element

M1.add("Rohit")
print(M1)

#Removing an element

M1.remove(7)
print(M1)

#Updating Multiple elements

M1.update([14,"Guava","Strawberry",18])
print(M1)

#Union of two sets

M7={"Mango",3.17}
print(M1.union(M7))

#Intersection of two sets

