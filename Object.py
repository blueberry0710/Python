#Object
#It is a specific instance of a class

class student:
    def __init__(self,name,rollnumber,pointer,gender):
        self.name=name
        self.rollnumber=rollnumber
        self.pointer=pointer
        self.gender=gender

    def studentdetails(self):
        print("Name of the student: ",self.name)
        print("Roll number of the student: ",self.rollnumber)
        print("Pointer of the student: ",self.pointer)
        print("Gender of the student: ",self.gender)

student1=student("Dhruv",7,80,"Male")

student1.studentdetails()