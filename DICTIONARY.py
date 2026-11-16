#Dictionary is an unordered collection of key value pairs enclosed with {}.
#Dictionary is mutable, which means we can change its content without changing its identity.

Fruits_Prices={"Guava":29,"Chikoo":18,"Strawberry":77}
print(type(Fruits_Prices))

#Exctracing Keys

print(Fruits_Prices.keys())

#Exctracting Values

print(Fruits_Prices.values())

#Exctracting Items

print(Fruits_Prices.items())

#Adding a new element

Fruits_Prices["Mango"]=45
print(Fruits_Prices)

#Updating an existing element

Fruits_Prices["Strawberry"]=70
Fruits_Prices["Guava"]=77
print(Fruits_Prices)

#Updating one Dictionary's element with another Dictionary's element

Fruits_Prices={'Guava': 77, 'Chikoo': 18, 'Strawberry': 70, 'Mango': 45}
Fruits_Prices_U={"Guava":11,"Chikoo":18,"Strawberry":7}
Fruits_Prices.update(Fruits_Prices_U)
print(Fruits_Prices)

#Removing an element

Fruits_Prices.pop("Mango")
print(Fruits_Prices)