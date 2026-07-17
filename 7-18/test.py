import socket

class Person:
    def __init__(self,name,age,gender,height,weight):
        self.name = name
        self.age = age
        self.gender = gender
        self.height = height
        self.weight = weight

    def eat(self):
        pass
    def sleep(self):
        pass
class Student(Person):
    def eat(self):
        print(f'干饭不积极，思想有问题。我{self.name}要干饭！干饭！干饭！！！')

    def sleep(self):
        print(f'不行了，俺不中嘞，{self.name}要睡觉！')



if __name__ == '__main__':
    s1 = Student('张三',18,'男',199,199)
    s1.eat()
    s1.sleep()
    host = socket.gethostname()
    print(host)