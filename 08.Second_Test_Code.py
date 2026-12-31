"""Part 1

Ask the user for their name, and then greet them using the phrase "Hello, NAME".
Of course, NAME should be replaced by the name they've given you!

Part 2

Ask the user for their age, and then print out how many months that is.
You only need to print the number of months out."""

name = input("Enter your name: ")
print(f"Hello, {name}")

age = input("Enter your age: ")
age2 = int(age)
months = age2 * 12
print(months)
