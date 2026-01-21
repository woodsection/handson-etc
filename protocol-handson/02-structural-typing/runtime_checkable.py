"""
Runtime Checkable Protocols

Demonstrates:
- @runtime_checkable decorator
- isinstance() with Protocols
- Limitations of runtime checking
"""

from typing import Protocol, runtime_checkable


# ============================================================
# Part 1: Basic Runtime Checking
# ============================================================

@runtime_checkable
class Printable(Protocol):
    """Can be checked at runtime with isinstance()"""
    def __str__(self) -> str: ...


class MyClass:
    def __str__(self) -> str:
        return "MyClass instance"


def demo_runtime_check():
    """Show isinstance() with Protocol"""
    
    obj = MyClass()
    
    # Works! Protocol checks for method existence
    if isinstance(obj, Printable):
        print(f"obj is Printable: {obj}")
    
    # Built-in types also work
    items = [42, "hello", [1, 2, 3], {"a": 1}]
    for item in items:
        if isinstance(item, Printable):
            print(f"  {type(item).__name__} is Printable")


# ============================================================
# Part 2: Checking Method Signatures
# ============================================================

@runtime_checkable
class Adder(Protocol):
    def add(self, x: int, y: int) -> int: ...


class GoodAdder:
    def add(self, x: int, y: int) -> int:
        return x + y


class BadAdder:
    def add(self, x: str) -> str:  # Wrong signature!
        return x + x


def demo_signature_limitation():
    """
    Runtime checking ONLY checks method existence,
    NOT signatures!
    """
    
    good = GoodAdder()
    bad = BadAdder()
    
    print("\nRuntime check results:")
    print(f"  GoodAdder is Adder: {isinstance(good, Adder)}")
    print(f"  BadAdder is Adder:  {isinstance(bad, Adder)}")
    
    print("\n⚠️  Note: BadAdder passes isinstance but has wrong signature!")
    print("    Runtime checks only verify method NAME exists.")
    print("    Use mypy for full signature checking.")


# ============================================================
# Part 3: Practical Use Cases
# ============================================================

@runtime_checkable
class Closeable(Protocol):
    def close(self) -> None: ...


@runtime_checkable
class Flushable(Protocol):
    def flush(self) -> None: ...


def safe_close(obj: object) -> bool:
    """Safely close an object if it supports it"""
    if isinstance(obj, Closeable):
        obj.close()
        return True
    return False


def safe_flush(obj: object) -> bool:
    """Safely flush an object if it supports it"""
    if isinstance(obj, Flushable):
        obj.flush()
        return True
    return False


class Connection:
    """Example resource that can be closed"""
    def __init__(self, name: str):
        self.name = name
        self.is_open = True
    
    def close(self) -> None:
        self.is_open = False
        print(f"    Closed {self.name}")


class BufferedWriter:
    """Example with both close and flush"""
    def __init__(self):
        self.buffer: list[str] = []
    
    def write(self, data: str) -> None:
        self.buffer.append(data)
    
    def flush(self) -> None:
        print(f"    Flushing {len(self.buffer)} items")
        self.buffer.clear()
    
    def close(self) -> None:
        self.flush()
        print("    Closed BufferedWriter")


def demo_safe_operations():
    """Demonstrate safe operations using isinstance"""
    
    objects = [
        Connection("DB"),
        BufferedWriter(),
        "just a string",
        [1, 2, 3],
    ]
    
    print("\nTrying to close various objects:")
    for obj in objects:
        name = type(obj).__name__
        closed = safe_close(obj)
        if not closed:
            print(f"    {name} is not Closeable")


# ============================================================
# Part 4: Combining with Type Guards
# ============================================================

from typing import TypeGuard


@runtime_checkable
class HasLength(Protocol):
    def __len__(self) -> int: ...


def is_has_length(obj: object) -> TypeGuard[HasLength]:
    """Type guard for HasLength protocol"""
    return isinstance(obj, HasLength)


def print_length_if_possible(obj: object) -> None:
    """Safely get length using type guard"""
    if is_has_length(obj):
        # Type checker knows obj has __len__ here
        print(f"  {type(obj).__name__} has length: {len(obj)}")
    else:
        print(f"  {type(obj).__name__} has no length")


def demo_type_guard():
    """Demonstrate type guards with Protocol"""
    
    print("\nChecking length of various objects:")
    
    items = [
        [1, 2, 3],
        "hello",
        {"a": 1, "b": 2},
        42,  # No __len__
        range(10),
    ]
    
    for item in items:
        print_length_if_possible(item)


# ============================================================
# Main
# ============================================================

def main():
    print("=" * 50)
    print("Runtime Checkable Protocols Demo")
    print("=" * 50)
    
    print("\n1. Basic isinstance() with Protocol:")
    demo_runtime_check()
    
    print("\n2. Signature Checking Limitation:")
    demo_signature_limitation()
    
    print("\n3. Safe Operations Pattern:")
    demo_safe_operations()
    
    print("\n4. Type Guards with Protocol:")
    demo_type_guard()
    
    print("\n" + "=" * 50)
    print("Summary:")
    print("  - @runtime_checkable enables isinstance()")
    print("  - Only checks method NAME, not signature")
    print("  - Use mypy for full type checking")
    print("  - Great for safe duck typing patterns")


if __name__ == "__main__":
    main()
