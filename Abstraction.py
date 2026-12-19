#Abstraction
#Abstraction means hiding the complex details and showing only what is necessary.
#You define what an object must do, and each subclass decides how it does it.


from abc import ABC , abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self):
        pass

class Rectangle(Shape):
    def __init__(self, w, h):
        self.w = w
        self.h = h

    def area(self):
        return self.w * self.h


r = Rectangle(4, 5)
print(r.area())    # 20

s = Shape()        # TypeError: can't instantiate abstract class