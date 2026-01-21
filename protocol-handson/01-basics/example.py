"""Protocol Basics"""

from typing import Protocol
from dataclasses import dataclass


# Define a Protocol - what interface we need
class Greeter(Protocol):
    """Anything that can greet"""
    def greet(self, name: str) -> str: ...


# Implementation 1 - No inheritance needed!
class FormalGreeter:
    def greet(self, name: str) -> str:
        return f"Good day, {name}."


# Implementation 2 - Different style
class CasualGreeter:
    def greet(self, name: str) -> str:
        return f"Hey {name}!"


# Implementation 3 - With extra methods
class MultilingualGreeter:
    def __init__(self, language: str = "en"):
        self.language = language
    
    def greet(self, name: str) -> str:
        if self.language == "es":
            return f"Hola, {name}!"
        return f"Hello, {name}!"
    
    def set_language(self, lang: str) -> None:
        self.language = lang


# Function that accepts any Greeter
def print_greeting(greeter: Greeter, name: str) -> None:
    """Works with any object that has greet() method"""
    print(greeter.greet(name))


def main():
    # All three work as Greeter!
    greeters = [
        FormalGreeter(),
        CasualGreeter(),
        MultilingualGreeter(),
    ]
    
    for greeter in greeters:
        print_greeting(greeter, "World")


if __name__ == "__main__":
    main()
