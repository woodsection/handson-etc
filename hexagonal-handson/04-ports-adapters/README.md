# Step 04: Port와 Adapter 도입

## 목표
- Protocol을 사용한 Port 정의
- Adapter 구현
- 의존성 역전 원칙(DIP) 적용

## 핵심 변경

```
04-ports-adapters/
├── domain/
│   ├── entities.py      # 도메인 엔티티
│   ├── ports.py         # Port (Protocol)
│   └── service.py       # 순수 비즈니스 로직
├── adapters/
│   └── sqlite_repository.py  # Adapter (구현체)
├── cli.py
└── main.py
```

## 의존성 방향

```
cli.py → service.py → ports.py ← sqlite_repository.py
           (도메인)      ↑              (인프라)
                    도메인이 정의한 인터페이스
```

**핵심:** 도메인이 인프라를 모른다!

## 실행

```bash
python main.py
```

## 핵심 코드 살펴보기

### 1. Entity (순수 데이터)

```python
# domain/entities.py
@dataclass
class Todo:
    id: int | None
    title: str
    completed: bool
    created_at: datetime
```

### 2. Port (인터페이스)

```python
# domain/ports.py
class TodoRepository(Protocol):
    def save(self, todo: Todo) -> Todo: ...
    def find_by_id(self, todo_id: int) -> Todo | None: ...
    def find_all(self) -> list[Todo]: ...
```

### 3. Service (순수 비즈니스 로직)

```python
# domain/service.py
class TodoService:
    def __init__(self, repository: TodoRepository):
        self._repo = repository  # 구체 타입이 아닌 Protocol!
```

### 4. Adapter (구현체)

```python
# adapters/sqlite_repository.py
class SqliteTodoRepository(TodoRepository):
    # Protocol 구현
```

## 다음 단계

이제 테스트가 쉬워졌습니다!

```bash
cd ../05-testing
```
