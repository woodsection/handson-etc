# Step 02: Structural Typing

## Goal
Understand how Protocol enables "duck typing with type safety."

## Run

```bash
python structural_typing.py
python -m mypy structural_typing.py --strict
```

## Key Concepts

### Structural vs Nominal Typing

**Nominal typing (ABC)**: "Is this class a subclass of X?"
```python
from abc import ABC, abstractmethod

class Animal(ABC):
    @abstractmethod
    def speak(self) -> str: ...

class Dog(Animal):  # Must inherit!
    def speak(self) -> str:
        return "Woof"
```

**Structural typing (Protocol)**: "Does this class have method X?"
```python
from typing import Protocol

class Speaker(Protocol):
    def speak(self) -> str: ...

class Dog:  # No inheritance needed!
    def speak(self) -> str:
        return "Woof"

# Dog is a Speaker because it has speak() method
```

### Protocol Features

1. **No inheritance required** - Just implement the methods
2. **Works with any class** - Including third-party classes
3. **Runtime checking** - Use `isinstance()` with `@runtime_checkable`
4. **Composition** - Protocols can extend other Protocols

## Files

- `structural_typing.py` - Examples of structural typing
- `runtime_checkable.py` - Runtime Protocol checking
- `protocol_composition.py` - Combining Protocols
