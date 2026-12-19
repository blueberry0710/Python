#Inheritance
#With this a class can derive property of another class

class vehicle:

    def __init__(self,mileage,cost):
        self.mileage=mileage
        self.cost=cost

    def showdetails(self):
        print("I am a vehicle")
        print("Mileage of vehice is: ",self.mileage)
        print("Cost of the vehicle is: ",self.cost)

class car(vehicle):
    def showcardetails(self):
        print("I am a car")

c1 = car(333,700000)
c1.showdetails()
c1.showcardetails()