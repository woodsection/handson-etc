"""
Protocol Composition

Demonstrates:
- Extending Protocols
- Combining multiple Protocols
- Generic Protocols
"""

from typing import Protocol, TypeVar, Generic, Iterable, Iterator


# ============================================================
# Part 1: Extending Protocols
# ============================================================

class Readable(Protocol):
    """Basic readable interface"""
    def read(self) -> str: ...


class Writable(Protocol):
    """Basic writable interface"""
    def write(self, data: str) -> None: ...


class ReadWritable(Readable, Writable, Protocol):
    """
    Combined Protocol - must have both read() and write()
    
    Note: Must include Protocol in bases when combining Protocols
    """
    pass


class FileBuffer:
    """Implements ReadWritable"""
    def __init__(self):
        self._data = ""
    
    def read(self) -> str:
        return self._data
    
    def write(self, data: str) -> None:
        self._data += data


def copy_data(source: Readable, dest: Writable) -> None:
    """Copy from any Readable to any Writable"""
    data = source.read()
    dest.write(data)


def transform(buffer: ReadWritable, transformer: callable) -> None:
    """
    Read, transform, and write back.
    Requires both read and write capabilities.
    """
    data = buffer.read()
    transformed = transformer(data)
    buffer._data = ""  # Clear buffer
    buffer.write(transformed)


# ============================================================
# Part 2: Protocol with Additional Methods
# ============================================================

class Closeable(Protocol):
    def close(self) -> None: ...


class Resource(Readable, Closeable, Protocol):
    """Readable resource that can be closed"""
    pass


class FileResource:
    """Implements Resource protocol"""
    def __init__(self, content: str):
        self._content = content
        self._closed = False
    
    def read(self) -> str:
        if self._closed:
            raise ValueError("Resource is closed")
        return self._content
    
    def close(self) -> None:
        self._closed = True


def read_and_close(resource: Resource) -> str:
    """Read data and ensure resource is closed"""
    try:
        return resource.read()
    finally:
        resource.close()


# ============================================================
# Part 3: Generic Protocols
# ============================================================

T = TypeVar("T")
T_co = TypeVar("T_co", covariant=True)
T_contra = TypeVar("T_contra", contravariant=True)


class Container(Protocol[T]):
    """Generic container protocol"""
    def get(self) -> T: ...
    def set(self, value: T) -> None: ...


class Box(Generic[T]):
    """Implements Container[T]"""
    def __init__(self, value: T):
        self._value = value
    
    def get(self) -> T:
        return self._value
    
    def set(self, value: T) -> None:
        self._value = value


class Comparable(Protocol):
    """Protocol for comparable objects"""
    def __lt__(self, other: "Comparable") -> bool: ...
    def __le__(self, other: "Comparable") -> bool: ...
    def __gt__(self, other: "Comparable") -> bool: ...
    def __ge__(self, other: "Comparable") -> bool: ...


CT = TypeVar("CT", bound=Comparable)


def find_max(items: Iterable[CT]) -> CT:
    """Find maximum in any iterable of comparable items"""
    iterator = iter(items)
    max_item = next(iterator)
    for item in iterator:
        if item > max_item:
            max_item = item
    return max_item


# ============================================================
# Part 4: Covariant and Contravariant Protocols
# ============================================================

class Producer(Protocol[T_co]):
    """
    Covariant producer - can only output T
    
    Producer[Dog] is subtype of Producer[Animal]
    (If you can produce Dogs, you can produce Animals)
    """
    def produce(self) -> T_co: ...


class Consumer(Protocol[T_contra]):
    """
    Contravariant consumer - can only input T
    
    Consumer[Animal] is subtype of Consumer[Dog]
    (If you can consume any Animal, you can consume Dogs)
    """
    def consume(self, item: T_contra) -> None: ...


class Animal:
    pass


class Dog(Animal):
    def bark(self) -> str:
        return "Woof!"


class DogFactory:
    """Producer of Dogs"""
    def produce(self) -> Dog:
        return Dog()


class AnimalShelter:
    """Consumer of any Animal"""
    def __init__(self):
        self.animals: list[Animal] = []
    
    def consume(self, item: Animal) -> None:
        self.animals.append(item)


def demo_variance():
    """Demonstrate variance in Protocols"""
    
    # DogFactory produces Dogs, which are Animals
    dog_factory: Producer[Dog] = DogFactory()
    animal_factory: Producer[Animal] = dog_factory  # OK - covariant
    
    # AnimalShelter consumes any Animal, including Dogs
    shelter: Consumer[Animal] = AnimalShelter()
    dog_consumer: Consumer[Dog] = shelter  # OK - contravariant
    
    # Use them
    dog = dog_factory.produce()
    dog_consumer.consume(dog)
    
    print("Variance demonstration successful!")


# ============================================================
# Part 5: Iterator and Iterable Protocols
# ============================================================

class MyIterator(Protocol[T_co]):
    """Custom iterator protocol"""
    def __next__(self) -> T_co: ...


class MyIterable(Protocol[T_co]):
    """Custom iterable protocol"""
    def __iter__(self) -> Iterator[T_co]: ...


class Counter:
    """Iterable counter from start to end"""
    def __init__(self, start: int, end: int):
        self.start = start
        self.end = end
    
    def __iter__(self) -> Iterator[int]:
        return CounterIterator(self.start, self.end)


class CounterIterator:
    """Iterator for Counter"""
    def __init__(self, current: int, end: int):
        self.current = current
        self.end = end
    
    def __iter__(self) -> "CounterIterator":
        return self
    
    def __next__(self) -> int:
        if self.current >= self.end:
            raise StopIteration
        value = self.current
        self.current += 1
        return value


def sum_iterable(items: MyIterable[int]) -> int:
    """Sum any iterable of ints"""
    total = 0
    for item in items:
        total += item
    return total


# ============================================================
# Demonstration
# ============================================================

def main():
    print("=" * 50)
    print("Protocol Composition Demo")
    print("=" * 50)
    
    print("\n1. ReadWritable Protocol:")
    buffer = FileBuffer()
    buffer.write("Hello")
    print(f"   Read: {buffer.read()}")
    transform(buffer, str.upper)
    print(f"   After transform: {buffer.read()}")
    
    print("\n2. Resource Protocol (Readable + Closeable):")
    resource = FileResource("Important data")
    data = read_and_close(resource)
    print(f"   Data: {data}")
    print(f"   Resource closed: {resource._closed}")
    
    print("\n3. Generic Container Protocol:")
    int_box: Container[int] = Box(42)
    print(f"   Box contains: {int_box.get()}")
    int_box.set(100)
    print(f"   After set: {int_box.get()}")
    
    str_box: Container[str] = Box("hello")
    print(f"   String box: {str_box.get()}")
    
    print("\n4. Comparable Protocol:")
    numbers = [3, 1, 4, 1, 5, 9, 2, 6]
    print(f"   Max of {numbers}: {find_max(numbers)}")
    
    words = ["apple", "banana", "cherry"]
    print(f"   Max of {words}: {find_max(words)}")
    
    print("\n5. Variance Demonstration:")
    demo_variance()
    
    print("\n6. Custom Iterable:")
    counter = Counter(1, 5)
    print(f"   Sum of Counter(1, 5): {sum_iterable(counter)}")


if __name__ == "__main__":
    main()
