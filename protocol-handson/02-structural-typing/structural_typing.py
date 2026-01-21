"""
Structural Typing with Protocol

Demonstrates:
- Protocol vs ABC
- Duck typing with type safety
- Working with existing classes
"""

from typing import Protocol, Any
from abc import ABC, abstractmethod


# ============================================================
# Part 1: Nominal vs Structural Typing
# ============================================================

# --- Nominal Typing (ABC approach) ---

class AnimalABC(ABC):
    """ABC requires inheritance"""
    @abstractmethod
    def speak(self) -> str: ...


class DogABC(AnimalABC):
    """Must explicitly inherit from AnimalABC"""
    def speak(self) -> str:
        return "Woof!"


# This class CANNOT be used as AnimalABC without modification
class ThirdPartyDog:
    """Imagine this comes from a library you don't control"""
    def speak(self) -> str:
        return "Bark!"


# --- Structural Typing (Protocol approach) ---

class Speaker(Protocol):
    """Protocol only cares about method signatures"""
    def speak(self) -> str: ...


class Cat:
    """No inheritance - just implements speak()"""
    def speak(self) -> str:
        return "Meow!"


class Parrot:
    """Also no inheritance"""
    def __init__(self, phrase: str):
        self.phrase = phrase
    
    def speak(self) -> str:
        return self.phrase


def make_speak(speaker: Speaker) -> str:
    """Works with ANY object that has speak() -> str"""
    return speaker.speak()


# ============================================================
# Part 2: Working with Existing Classes
# ============================================================

# Protocol for file-like objects
class Readable(Protocol):
    def read(self, n: int = -1) -> str: ...


class Writable(Protocol):
    def write(self, data: str) -> int: ...


class StringBuffer:
    """Our custom class that acts like a file"""
    def __init__(self):
        self._data = ""
        self._pos = 0
    
    def read(self, n: int = -1) -> str:
        if n < 0:
            result = self._data[self._pos:]
            self._pos = len(self._data)
        else:
            result = self._data[self._pos:self._pos + n]
            self._pos += n
        return result
    
    def write(self, data: str) -> int:
        self._data += data
        return len(data)


def read_all(source: Readable) -> str:
    """Works with any Readable - files, StringIO, our StringBuffer"""
    return source.read()


def write_data(dest: Writable, data: str) -> None:
    """Works with any Writable"""
    dest.write(data)


# ============================================================
# Part 3: Protocol with Properties
# ============================================================

class Sized(Protocol):
    """Protocol can include properties"""
    @property
    def size(self) -> int: ...


class Container:
    """Implements Sized protocol with a property"""
    def __init__(self, items: list):
        self._items = items
    
    @property
    def size(self) -> int:
        return len(self._items)


class Database:
    """Different implementation of Sized"""
    def __init__(self):
        self._records = {}
    
    @property
    def size(self) -> int:
        return len(self._records)
    
    def add(self, key: str, value: Any) -> None:
        self._records[key] = value


def print_size(obj: Sized) -> None:
    """Works with any Sized object"""
    print(f"Size: {obj.size}")


# ============================================================
# Part 4: Protocol with __call__
# ============================================================

class Callable(Protocol):
    """Protocol for callable objects"""
    def __call__(self, x: int) -> int: ...


class Doubler:
    """Class that acts like a function"""
    def __call__(self, x: int) -> int:
        return x * 2


class Multiplier:
    """Configurable multiplier"""
    def __init__(self, factor: int):
        self.factor = factor
    
    def __call__(self, x: int) -> int:
        return x * self.factor


def apply_operation(op: Callable, value: int) -> int:
    """Works with any callable matching signature"""
    return op(value)


# ============================================================
# Demonstration
# ============================================================

def main():
    print("=" * 50)
    print("Part 1: Structural vs Nominal Typing")
    print("=" * 50)
    
    # These all work with Speaker protocol
    speakers = [
        Cat(),
        Parrot("Hello!"),
        ThirdPartyDog(),  # Works! No inheritance needed
    ]
    
    for speaker in speakers:
        print(f"  {type(speaker).__name__}: {make_speak(speaker)}")
    
    print()
    print("=" * 50)
    print("Part 2: File-like Objects")
    print("=" * 50)
    
    buffer = StringBuffer()
    write_data(buffer, "Hello, World!")
    buffer._pos = 0  # Reset for reading
    print(f"  Read from buffer: {read_all(buffer)}")
    
    # Also works with real file-like objects
    from io import StringIO
    sio = StringIO("Data from StringIO")
    print(f"  Read from StringIO: {read_all(sio)}")
    
    print()
    print("=" * 50)
    print("Part 3: Protocol with Properties")
    print("=" * 50)
    
    container = Container([1, 2, 3, 4, 5])
    database = Database()
    database.add("a", 1)
    database.add("b", 2)
    
    print(f"  Container: ", end="")
    print_size(container)
    print(f"  Database:  ", end="")
    print_size(database)
    
    print()
    print("=" * 50)
    print("Part 4: Callable Protocol")
    print("=" * 50)
    
    operations: list[Callable] = [
        Doubler(),
        Multiplier(3),
        lambda x: x + 10,  # Regular functions work too!
    ]
    
    value = 5
    for op in operations:
        result = apply_operation(op, value)
        print(f"  {type(op).__name__}({value}) = {result}")


if __name__ == "__main__":
    main()
