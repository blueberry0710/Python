#Lists
#It is an ordered collection of elements enclosed within []
#It is a mutable

l1=[7,10.10,"We are the spartans","Dhruv",10+3j]
print(l1[3])
print(l1[2:5])
print(l1[ :3])
print(l1[-1])
l1[0]=10
print(l1[0])
l1.pop(0)
print(l1[0])
l1.append(0)
print(l1)
l1.reverse()
print(l1)
l2=["dhruv","cyber","biotech","msa"]
l2.sort()
print(l2)
l2.insert(2,"msa.rait")
print(l2)
print(l1+l2)
print(3*l1)
print(2*l2)