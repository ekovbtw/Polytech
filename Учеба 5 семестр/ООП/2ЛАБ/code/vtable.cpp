#include <iostream>

class IAnimal {
public:
    virtual void makeSound() = 0;
    virtual void move() = 0;

    virtual ~IAnimal() = default;
};

class Animal : public IAnimal {
public:
    void makeSound() override {
        std::cout << "Some animal sound\n";
    }
};

class Dog : public Animal {
public:
    void makeSound() override {
        std::cout << "Woof!\n";
    }

    void move() override {
        std::cout << "Dog is running\n";
    }
};


class Cat : public Animal {
public:
    void makeSound() override {
        std::cout << "Meow!\n";
    }

    void move() override {
        std::cout << "Cat is walking\n";
    }
};

int main() {
    Dog dog;
    Cat cat;

    Animal* animal = &dog;
    animal->makeSound();
    animal->move();

    animal = &cat;
    animal->makeSound();
    animal->move();

    return 0;
}