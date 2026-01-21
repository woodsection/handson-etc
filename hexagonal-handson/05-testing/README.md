# Step 05: Mock Repository로 테스트

## 목표
- InMemory Repository 구현
- DB 없이 비즈니스 로직 테스트
- 테스트 속도 향상 체험

## 핵심: 테스트용 Adapter

```
05-testing/
├── domain/          # 04와 동일
├── adapters/
│   ├── sqlite_repository.py
│   └── inmemory_repository.py  # 테스트용!
└── test_service.py  # DB 없이 테스트!
```

## 실행

```bash
pytest test_service.py -v
```

## InMemory Repository

```python
class InMemoryTodoRepository(TodoRepository):
    def __init__(self):
        self._todos: dict[int, Todo] = {}
        self._counter = 0
    
    def save(self, todo: Todo) -> Todo:
        if todo.id is None:
            self._counter += 1
            todo.id = self._counter
        self._todos[todo.id] = todo
        return todo
```

**장점:**
1. DB 없이 테스트 가능
2. 테스트 속도 매우 빠름
3. 각 테스트마다 깨끗한 상태

## 테스트 비교

### Before (DB 필요)
```python
def test_add_todo(service):
    # 실제 DB 파일 생성됨
    # 테스트 후 정리 필요
    # 느림
```

### After (DB 불필요)
```python
def test_add_todo():
    repo = InMemoryTodoRepository()  # 메모리만 사용
    service = TodoService(repo)
    
    todo = service.create_todo("테스트")
    assert todo.id == 1  # 빠름!
```

## 다음 단계

여러 Adapter를 구현해봅니다.

```bash
cd ../06-multiple-adapters
```
