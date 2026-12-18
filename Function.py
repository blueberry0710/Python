#Functions
#A function is a block of code that performs a specific task whenever it is called.

def calculateavg(a,b): #defining Function and a,b are arguments
    avg=(a+b)/2
    print(avg)

def greater(a,b):
    if( a>b) :
        print("a is greater than b")
    else:
        print("b is greater than a")

a=7
b=10
calculateavg(a,b)
greater(a,b)
c=18
d=45
calculateavg(c,d)
greater(c,d)