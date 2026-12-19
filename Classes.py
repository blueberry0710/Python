#Classes
#It is a template for real world entities.It has its ow properties and beahviour.
#It is a user defined datatype.

class phone:
    def make_call(self):
        print("Making a phone call")
    def play_game(self):
        print("Playing Games")

p1=phone()

print(p1.make_call())
print(p1.play_game())