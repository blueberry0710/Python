"""It is the process of inserting variables,values or expressions into a text"""

age = 20
print(f"My age is {age}")

details = f"I am Dhruv and my age is {age}"
print(details)

""".format() helps to fill {} in a string with values you pass in"""

name = "Dhruv"
greeting = "Hello, I am {}"
final_greeting = greeting.format(name)
print(final_greeting)

name = "Radhey"
final2_greeting = greeting.format(name)
print(final2_greeting)
