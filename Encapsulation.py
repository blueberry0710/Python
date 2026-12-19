#Encapsulation
#It referred as bundling of attributes and methods in a single class

class Account:
    def __init__(self, balance):
        self.__balance = balance

    def deposit(self, amount):
        if amount > 0:
            self.__balance += amount

    def get_balance(self):
        return self.__balance


a = Account(1000)
a.deposit(500)
print(a.get_balance())
print(a.__balance)       