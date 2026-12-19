#Dictionary
#It is an unordered collection of elements enclosed with {}
#It is mutable

fruits={"Guava":50,"Apple":30,"Tamrind":40}
print(fruits.items())
print(fruits.keys())
print(fruits.values())
fruits["Guava"]=60
print(fruits.items())
fruits["Mango"]=100
print(fruits.items())
fruits1={"Cherry":60,"Peach":80}
fruits.update(fruits1)
print(fruits)
fruits.pop("Apple")
print(fruits)