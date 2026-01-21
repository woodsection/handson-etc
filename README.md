# 기술 스택 학습 가이드

> project-template 코드베이스 기반 실무 중심 학습 자료

---

## 목차

1. [Hexagonal Architecture (헥사고날 아키텍처)](#1-hexagonal-architecture-헥사고날-아키텍처)
2. [Repository Pattern](#2-repository-pattern)
3. [Protocol (typing)](#3-protocol-typing)
4. [Celery](#4-celery)
5. [OpenTelemetry](#5-opentelemetry)
6. [Alembic](#6-alembic)
7. [Testcontainers](#7-testcontainers)
8. [Kubernetes](#8-kubernetes)
9. [Helm](#9-helm)
10. [ArgoCD](#10-argocd)
11. [SOPS](#11-sops)

---

# 1. Hexagonal Architecture (헥사고날 아키텍처)

## 학습 목표

이 기술을 배우면:
- 비즈니스 로직을 프레임워크/DB로부터 완전히 분리할 수 있다
- 테스트하기 쉬운 코드를 작성할 수 있다
- DB나 외부 서비스를 쉽게 교체할 수 있다
- 코드의 의도를 더 명확하게 전달할 수 있다

## 사전 지식

- Python 클래스와 상속 기본
- 의존성 주입(DI) 개념
- SOLID 원칙 중 DIP (의존성 역전 원칙)

## 왜 레이어를 분리하는가?

### 문제: 전통적인 3-tier 아키텍처

```
┌─────────────────────────────────────────┐
│  Presentation Layer (FastAPI Router)    │
│              ↓                          │
│  Business Layer (Service)               │
│              ↓                          │
│  Data Layer (SQLAlchemy + DB)           │
└─────────────────────────────────────────┘
```

**문제점:**
1. 비즈니스 로직이 SQLAlchemy에 직접 의존
2. DB 없이 테스트 불가능
3. ORM 변경 시 모든 레이어 수정 필요
4. "PostgreSQL을 MongoDB로 바꿔주세요" → 대규모 리팩토링

### 해결: Hexagonal Architecture (Ports & Adapters)

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│   ┌─────────────┐                    ┌─────────────┐       │
│   │   FastAPI   │ ──────────────────►│   Domain    │       │
│   │   Router    │   Driving Adapter  │   (Pure)    │       │
│   └─────────────┘                    │             │       │
│                                      │  Entities   │       │
│                                      │  Ports      │       │
│                                      │  Use Cases  │       │
│   ┌─────────────┐                    │             │       │
│   │ SQLAlchemy  │ ◄──────────────────│             │       │
│   │ Repository  │   Driven Adapter   └─────────────┘       │
│   └─────────────┘                                          │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**핵심 원칙:** 도메인이 중심이고, 모든 의존성은 도메인을 향한다.

## 핵심 개념

### 1. Port (포트)
- 도메인이 외부와 통신하는 **인터페이스**
- Python에서는 `typing.Protocol`로 구현
- "나는 이런 기능이 필요해" 선언

### 2. Adapter (어댑터)
- Port를 **실제로 구현**하는 코드
- Driving Adapter: 도메인을 호출 (Router, CLI)
- Driven Adapter: 도메인이 호출 (Repository, API Client)

### 3. Domain (도메인)
- 순수한 비즈니스 로직
- **프레임워크 의존성 ZERO**
- Entity, Use Case, Port 정의

## project-template 구조 분석

```
apps/backend-core/backend_core/
├── domain/                    # 🏛️ 도메인 레이어 (핵심)
│   └── tasks/
│       ├── entities.py        # 도메인 엔티티 (순수 Python)
│       ├── ports.py           # Port 정의 (Protocol)
│       └── service.py         # Use Case 함수들
├── adapters/                  # 🔌 어댑터 레이어 (구현)
│   └── tasks/
│       └── sqlalchemy_task_repository.py  # Port 구현체
├── services/                  # 🎭 애플리케이션 레이어 (조율)
│   └── task_service.py        # Router와 Domain 연결
├── routers/                   # 🌐 프레젠테이션 (FastAPI)
│   └── tasks.py               # HTTP 엔드포인트
└── models/rdb/                # 💾 인프라 (ORM)
    └── task.py                # SQLAlchemy 모델
```

### 의존성 방향

```
routers → services → domain ← adapters
   │          │         ↑         ↑
 (HTTP)  (orchestrate) (pure)   (infra)
```

**핵심 규칙:** Domain 레이어는 외부를 절대 import 하지 않는다!

## 실제 코드 분석

### 1. 도메인 엔티티 (`domain/tasks/entities.py`)

```python
from dataclasses import dataclass
from datetime import datetime

@dataclass(slots=True)
class TaskEntity:
    """도메인 관점의 Task - 순수 Python, 프레임워크 의존성 ZERO"""
    
    id: str | None
    name: str
    status: str
    created_at: datetime | None = None
    updated_at: datetime | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    result: dict | None = None
    error: str | None = None
    retry_count: int = 0
    queue: str = "default"
```

**왜 이렇게?**
- `@dataclass`: 보일러플레이트 제거
- `slots=True`: 메모리 효율성
- ORM 모델과 별개 → DB 스키마 변경이 도메인에 영향 없음

### 2. Port 정의 (`domain/tasks/ports.py`)

```python
from typing import Protocol
from .entities import TaskEntity

class TaskRepository(Protocol):
    """Task 저장소에 대한 도메인 포트.
    
    인프라(ORM, DB 등)를 알지 못하고 TaskEntity 단위로만 읽고/쓴다.
    """
    
    async def list_tasks(
        self, page: int, size: int, status: str | None = None
    ) -> tuple[list[TaskEntity], int]: ...
    
    async def get_task(self, task_id: str) -> TaskEntity | None: ...
    
    async def create_task(self, task: TaskEntity) -> TaskEntity: ...
    
    async def update_task_status(
        self, task_id: str, new_status: str, *, now: datetime
    ) -> TaskEntity | None: ...
```

**왜 Protocol?**
- 명시적 상속 불필요 (duck typing)
- 도메인이 인프라를 모르면서도 계약 정의
- 테스트 시 Mock 쉽게 주입

### 3. Use Case (`domain/tasks/service.py`)

```python
from .entities import TaskEntity
from .ports import TaskRepository

async def create_task_usecase(
    repo: TaskRepository,  # Port를 받음 (구체 구현체 아님!)
    *,
    task_id: str,
    name: str,
    queue: str,
    now: datetime,
) -> TaskEntity:
    task = TaskEntity(
        id=task_id,
        name=name,
        status="PENDING",
        created_at=now,
        updated_at=now,
        queue=queue or "default",
    )
    return await repo.create_task(task)
```

**왜 이렇게?**
- `repo: TaskRepository` → Protocol 타입으로 받음
- 실제로는 SQLAlchemy든 MongoDB든 뭐든 들어올 수 있음
- 테스트 시 InMemoryRepository 주입 가능

### 4. Adapter 구현 (`adapters/tasks/sqlalchemy_task_repository.py`)

```python
from sqlalchemy.ext.asyncio import AsyncSession
from ...domain.tasks.entities import TaskEntity
from ...domain.tasks.ports import TaskRepository
from ...models.rdb.task import Task  # ORM 모델

class SqlAlchemyTaskRepository(TaskRepository):
    """TaskRepository의 SQLAlchemy 구현체."""
    
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
    
    @staticmethod
    def _to_entity(model: Task) -> TaskEntity:
        """ORM 모델 → 도메인 엔티티 변환"""
        return TaskEntity(
            id=model.id,
            name=model.name,
            status=model.status,
            # ... 나머지 필드
        )
    
    async def create_task(self, task: TaskEntity) -> TaskEntity:
        model = Task(
            id=task.id,
            name=task.name,
            status=task.status,
            # ... ORM 모델 생성
        )
        self._session.add(model)
        await self._session.flush()
        await self._session.refresh(model)
        return self._to_entity(model)
```

**핵심 패턴: `_to_entity()` 변환 메서드**
- ORM 모델 ↔ 도메인 엔티티 경계 명확
- 도메인이 ORM에 오염되지 않음

### 5. 서비스 레이어 (조율)

```python
# services/task_service.py
from ..adapters.tasks import get_task_repository
from ..domain.tasks import create_task_usecase

async def create_task(session: AsyncSession, task_request: TaskRequest) -> TaskResponse:
    repo = get_task_repository(session)  # Adapter 생성
    entity = await create_task_usecase(repo, ...)  # Domain 호출
    return _entity_to_response(entity)  # Schema 변환
```

## 핸즈온 예제

### 예제 1: 전통적 방식 vs Hexagonal

**전통적 방식 (❌ 도메인이 ORM에 의존)**
```python
# services/user_service.py
from sqlalchemy.orm import Session
from models import User  # ORM 직접 의존

def create_user(db: Session, email: str, name: str):
    user = User(email=email, name=name)  # ORM 모델 직접 사용
    db.add(user)
    db.commit()
    return user
```

**Hexagonal 방식 (✅ 도메인이 순수)**
```python
# domain/users/entities.py
@dataclass
class UserEntity:
    id: int | None
    email: str
    name: str

# domain/users/ports.py
class UserRepository(Protocol):
    async def create(self, user: UserEntity) -> UserEntity: ...

# domain/users/service.py (Use Case)
async def create_user_usecase(repo: UserRepository, email: str, name: str) -> UserEntity:
    user = UserEntity(id=None, email=email, name=name)
    return await repo.create(user)

# adapters/users/sqlalchemy_user_repository.py
class SqlAlchemyUserRepository(UserRepository):
    def __init__(self, session: AsyncSession):
        self._session = session
    
    async def create(self, user: UserEntity) -> UserEntity:
        db_user = UserModel(email=user.email, name=user.name)
        self._session.add(db_user)
        await self._session.flush()
        return UserEntity(id=db_user.id, email=db_user.email, name=db_user.name)
```

### 예제 2: 테스트용 Mock Repository

```python
# tests/mocks.py
class InMemoryUserRepository(UserRepository):
    def __init__(self):
        self._users: dict[int, UserEntity] = {}
        self._counter = 0
    
    async def create(self, user: UserEntity) -> UserEntity:
        self._counter += 1
        user.id = self._counter
        self._users[user.id] = user
        return user

# tests/test_user_usecase.py
async def test_create_user():
    repo = InMemoryUserRepository()  # DB 없이 테스트!
    user = await create_user_usecase(repo, "test@example.com", "Test")
    assert user.id == 1
    assert user.email == "test@example.com"
```

## 흔한 실수 & 안티패턴

### ❌ 안티패턴 1: 도메인에서 ORM import

```python
# domain/users/service.py
from sqlalchemy.orm import Session  # ❌ 절대 금지!
from models import User  # ❌ ORM 모델 직접 사용

def create_user(db: Session, ...):  # ❌ Session이 도메인에?
    ...
```

### ❌ 안티패턴 2: Entity에 ORM 관계 포함

```python
@dataclass
class UserEntity:
    id: int
    email: str
    posts: list["PostModel"]  # ❌ ORM 모델 참조
```

### ❌ 안티패턴 3: Use Case에서 HTTP 응답 반환

```python
# domain/users/service.py
from fastapi import HTTPException  # ❌ 프레임워크 의존

async def get_user_usecase(repo, user_id):
    user = await repo.get(user_id)
    if not user:
        raise HTTPException(404)  # ❌ HTTP는 도메인이 알 바 아님
    return user
```

**올바른 방법:**
```python
# domain/users/service.py
async def get_user_usecase(repo, user_id) -> UserEntity | None:
    return await repo.get(user_id)  # None 반환, 판단은 Router에서

# routers/users.py
user = await get_user_usecase(repo, user_id)
if not user:
    raise HTTPException(404)  # ✅ Router에서 HTTP 처리
```

## DDD(Domain-Driven Design)와의 관계

Hexagonal Architecture는 DDD 구현을 위한 **아키텍처 패턴**:

| DDD 개념 | Hexagonal 매핑 |
|---------|---------------|
| Entity | `domain/entities.py` |
| Value Object | `@dataclass` (불변) |
| Repository | Port + Adapter |
| Domain Service | `domain/service.py` |
| Application Service | `services/` |
| Aggregate Root | Entity 중 하나가 담당 |

## 심화 주제

1. **CQRS (Command Query Responsibility Segregation)**
   - 읽기/쓰기 모델 분리
   - 복잡한 조회는 별도 Query 모델

2. **Event Sourcing**
   - 상태 대신 이벤트 저장
   - 도메인 이벤트 발행

3. **Bounded Context**
   - 도메인 경계 정의
   - Context Map 작성

## 참고 자료

- [Alistair Cockburn - Hexagonal Architecture (원문)](https://alistair.cockburn.us/hexagonal-architecture/)
- [Netflix - Hexagonal Architecture at Scale](https://netflixtechblog.com/)
- project-template: `apps/backend-core/backend_core/domain/`

---

# 2. Repository Pattern

## 학습 목표

이 기술을 배우면:
- 데이터 접근 로직을 비즈니스 로직에서 분리할 수 있다
- DB 종류에 상관없이 동일한 인터페이스로 데이터 접근 가능
- 테스트 시 실제 DB 없이 Mock Repository 사용 가능

## 사전 지식

- SQLAlchemy 기본 사용법
- async/await 패턴
- Hexagonal Architecture의 Port 개념

## 왜 DB 접근을 추상화하는가?

### 문제: 직접 ORM 사용

```python
# 서비스에서 SQLAlchemy 직접 사용
async def get_users(db: AsyncSession):
    result = await db.execute(select(User).where(User.is_active == True))
    return result.scalars().all()  # ORM 모델 직접 반환
```

**문제점:**
1. 비즈니스 로직이 SQLAlchemy 문법에 의존
2. MongoDB로 바꾸려면 모든 서비스 수정
3. 테스트 시 실제 DB 필요

### 해결: Repository로 추상화

```python
# Repository가 데이터 접근 책임
class UserRepository(Protocol):
    async def list_active(self) -> list[UserEntity]: ...

# 서비스는 Repository만 사용
async def get_users(repo: UserRepository):
    return await repo.list_active()  # 도메인 엔티티 반환
```

## Active Record vs Repository 패턴

### Active Record (Django ORM 스타일)
```python
# 모델이 자체적으로 CRUD
user = User.objects.create(email="test@test.com")
user.save()
users = User.objects.filter(is_active=True)
```

**특징:**
- 간단하고 직관적
- 모델과 persistence 결합
- 테스트 시 DB 필요

### Repository 패턴 (DDD 스타일)
```python
# Repository가 CRUD 담당
user = UserEntity(email="test@test.com")
saved_user = await repo.create(user)
users = await repo.list_by_status(is_active=True)
```

**특징:**
- 도메인과 persistence 분리
- 구현체 교체 용이
- 테스트 시 Mock 가능

## project-template 분석

### Port (인터페이스)
```python
# domain/tasks/ports.py
class TaskRepository(Protocol):
    async def list_tasks(
        self, page: int, size: int, status: str | None = None
    ) -> tuple[list[TaskEntity], int]: ...
    
    async def get_task(self, task_id: str) -> TaskEntity | None: ...
    async def create_task(self, task: TaskEntity) -> TaskEntity: ...
```

### Adapter (구현체)
```python
# adapters/tasks/sqlalchemy_task_repository.py
class SqlAlchemyTaskRepository(TaskRepository):
    def __init__(self, session: AsyncSession):
        self._session = session
    
    @staticmethod
    def _to_entity(model: Task) -> TaskEntity:
        """ORM 모델 → 도메인 엔티티 변환"""
        return TaskEntity(
            id=model.id,
            name=model.name,
            status=model.status,
            created_at=model.created_at,
            # ...
        )
    
    async def list_tasks(self, page: int, size: int, status: str | None = None):
        stmt = select(Task).order_by(Task.created_at.desc())
        if status:
            stmt = stmt.where(Task.status == status)
        
        # 페이지네이션 처리
        paginated = await paginate_query(self._session, stmt, page, size)
        
        # ORM → Entity 변환
        entities = [self._to_entity(m) for m in paginated.items]
        return entities, paginated.page_info.total
```

### Factory 함수
```python
# adapters/tasks/__init__.py
def get_task_repository(session: AsyncSession) -> TaskRepository:
    return SqlAlchemyTaskRepository(session)
```

## 핸즈온 예제

### 예제 1: 기본 Repository 구현

```python
# 1. 도메인 엔티티
@dataclass
class ProductEntity:
    id: int | None
    name: str
    price: Decimal
    stock: int

# 2. Port 정의
class ProductRepository(Protocol):
    async def get_by_id(self, product_id: int) -> ProductEntity | None: ...
    async def save(self, product: ProductEntity) -> ProductEntity: ...
    async def list_in_stock(self) -> list[ProductEntity]: ...

# 3. SQLAlchemy 구현
class SqlAlchemyProductRepository(ProductRepository):
    def __init__(self, session: AsyncSession):
        self._session = session
    
    async def get_by_id(self, product_id: int) -> ProductEntity | None:
        result = await self._session.execute(
            select(ProductModel).where(ProductModel.id == product_id)
        )
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None
    
    async def list_in_stock(self) -> list[ProductEntity]:
        result = await self._session.execute(
            select(ProductModel).where(ProductModel.stock > 0)
        )
        return [self._to_entity(m) for m in result.scalars()]
```

### 예제 2: InMemory Repository (테스트용)

```python
class InMemoryProductRepository(ProductRepository):
    def __init__(self):
        self._products: dict[int, ProductEntity] = {}
        self._counter = 0
    
    async def get_by_id(self, product_id: int) -> ProductEntity | None:
        return self._products.get(product_id)
    
    async def save(self, product: ProductEntity) -> ProductEntity:
        if product.id is None:
            self._counter += 1
            product.id = self._counter
        self._products[product.id] = product
        return product
    
    async def list_in_stock(self) -> list[ProductEntity]:
        return [p for p in self._products.values() if p.stock > 0]

# 테스트
async def test_list_in_stock():
    repo = InMemoryProductRepository()
    await repo.save(ProductEntity(None, "A", Decimal("10"), stock=5))
    await repo.save(ProductEntity(None, "B", Decimal("20"), stock=0))
    
    in_stock = await repo.list_in_stock()
    assert len(in_stock) == 1
    assert in_stock[0].name == "A"
```

### 예제 3: 복잡한 쿼리 처리

```python
class TaskRepository(Protocol):
    # 단순 CRUD
    async def get(self, task_id: str) -> TaskEntity | None: ...
    async def save(self, task: TaskEntity) -> TaskEntity: ...
    
    # 복잡한 조회 (도메인 관점으로 명명)
    async def find_pending_older_than(self, hours: int) -> list[TaskEntity]: ...
    async def count_by_status(self) -> dict[str, int]: ...

# 구현체에서 복잡한 쿼리 처리
class SqlAlchemyTaskRepository(TaskRepository):
    async def find_pending_older_than(self, hours: int) -> list[TaskEntity]:
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        stmt = select(Task).where(
            Task.status == "PENDING",
            Task.created_at < cutoff
        )
        result = await self._session.execute(stmt)
        return [self._to_entity(m) for m in result.scalars()]
```

## Repository의 책임 범위

### 포함하는 것 ✅
- CRUD 연산
- 도메인 관점의 조회 (find_by_*, list_*, count_*)
- 페이지네이션
- 필터링

### 포함하지 않는 것 ❌
- 비즈니스 로직 (Use Case에서 처리)
- 트랜잭션 관리 (Service Layer에서 처리)
- HTTP/응답 포맷팅

## Unit of Work 패턴

여러 Repository의 트랜잭션을 하나로 묶기:

```python
class UnitOfWork(Protocol):
    users: UserRepository
    orders: OrderRepository
    
    async def commit(self) -> None: ...
    async def rollback(self) -> None: ...

class SqlAlchemyUnitOfWork(UnitOfWork):
    def __init__(self, session: AsyncSession):
        self._session = session
        self.users = SqlAlchemyUserRepository(session)
        self.orders = SqlAlchemyOrderRepository(session)
    
    async def commit(self):
        await self._session.commit()
    
    async def rollback(self):
        await self._session.rollback()

# 사용
async def create_order_with_user(uow: UnitOfWork, ...):
    user = await uow.users.create(...)
    order = await uow.orders.create(..., user_id=user.id)
    await uow.commit()  # 한 번에 커밋
```

## 흔한 실수

### ❌ Repository에서 ORM 모델 직접 반환
```python
async def get_task(self, task_id: str) -> Task:  # ❌ ORM 모델
    return await self._session.get(Task, task_id)
```

### ✅ 도메인 엔티티로 변환 후 반환
```python
async def get_task(self, task_id: str) -> TaskEntity | None:  # ✅
    model = await self._session.get(Task, task_id)
    return self._to_entity(model) if model else None
```

## 참고 자료

- Martin Fowler - Repository Pattern
- project-template: `apps/backend-core/backend_core/adapters/`

---

# 3. Protocol (typing)

## 학습 목표

이 기술을 배우면:
- 명시적 상속 없이 인터페이스 정의 가능
- Duck Typing을 타입 안전하게 사용
- 더 유연한 의존성 주입 구현
- mypy로 정적 타입 검사 가능

## 사전 지식

- Python 타입 힌팅 기본
- ABC (Abstract Base Class) 개념
- Duck Typing 이해

## 왜 ABC 대신 Protocol을 쓰는가?

### Nominal Subtyping (ABC)

```python
from abc import ABC, abstractmethod

class Repository(ABC):
    @abstractmethod
    def save(self, entity): ...

# 반드시 상속해야 함
class UserRepository(Repository):  # ← 명시적 상속 필수
    def save(self, entity):
        ...
```

**문제점:**
- 외부 라이브러리 클래스에 인터페이스 적용 불가
- 테스트용 Mock 만들 때도 상속 필요
- "이미 있는 클래스가 인터페이스를 만족하는데 상속을 안 했네?"

### Structural Subtyping (Protocol)

```python
from typing import Protocol

class Repository(Protocol):
    def save(self, entity) -> None: ...

# 상속 없이도 호환!
class UserRepository:  # ← Protocol 상속 안 해도 됨
    def save(self, entity) -> None:  # 메서드 시그니처만 맞으면 OK
        ...

def use_repo(repo: Repository):  # UserRepository 전달 가능!
    repo.save(entity)
```

## Duck Typing vs Protocol vs ABC

| 특성 | Duck Typing | Protocol | ABC |
|------|-------------|----------|-----|
| 타입 체크 | 런타임만 | 정적 + 런타임 | 정적 + 런타임 |
| 상속 필요 | ❌ | ❌ | ✅ |
| IDE 자동완성 | ❌ | ✅ | ✅ |
| 외부 클래스 적용 | ✅ | ✅ | ❌ |

## project-template 분석

### Port를 Protocol로 정의

```python
# domain/tasks/ports.py
from typing import Protocol
from .entities import TaskEntity

class TaskRepository(Protocol):
    """인프라를 알지 못하고 TaskEntity 단위로만 읽고/쓴다."""
    
    async def list_tasks(
        self, page: int, size: int, status: str | None = None
    ) -> tuple[list[TaskEntity], int]: ...
    
    async def get_task(self, task_id: str) -> TaskEntity | None: ...
    async def create_task(self, task: TaskEntity) -> TaskEntity: ...
```

### 구현체 (상속 선언은 문서화 목적)

```python
# adapters/tasks/sqlalchemy_task_repository.py
class SqlAlchemyTaskRepository(TaskRepository):  # Protocol 상속은 선택적
    """TaskRepository의 SQLAlchemy 구현체."""
    
    async def list_tasks(self, page, size, status=None):
        # 시그니처가 맞으면 Protocol 호환
        ...
```

**Note:** `TaskRepository`를 상속하는 이유:
1. 문서화 (어떤 Protocol 구현인지 명시)
2. IDE 자동완성 도움
3. mypy 검증 강화

## 핸즈온 예제

### 예제 1: ABC → Protocol 변환

```python
# Before: ABC
from abc import ABC, abstractmethod

class Cache(ABC):
    @abstractmethod
    def get(self, key: str) -> str | None: ...
    
    @abstractmethod
    def set(self, key: str, value: str, ttl: int = 300) -> None: ...

class RedisCache(Cache):  # 상속 필수
    def get(self, key: str) -> str | None:
        return self._redis.get(key)
    
    def set(self, key: str, value: str, ttl: int = 300) -> None:
        self._redis.setex(key, ttl, value)

# After: Protocol
from typing import Protocol

class Cache(Protocol):
    def get(self, key: str) -> str | None: ...
    def set(self, key: str, value: str, ttl: int = 300) -> None: ...

class RedisCache:  # 상속 없이도 Cache 타입으로 사용 가능!
    def get(self, key: str) -> str | None:
        return self._redis.get(key)
    
    def set(self, key: str, value: str, ttl: int = 300) -> None:
        self._redis.setex(key, ttl, value)

def use_cache(cache: Cache):  # RedisCache 전달 가능
    cache.set("key", "value")
```

### 예제 2: 의존성 역전 (DIP)

```python
from typing import Protocol

# 고수준 모듈이 정의하는 인터페이스
class NotificationSender(Protocol):
    def send(self, to: str, message: str) -> bool: ...

# 저수준 모듈들 (Protocol 상속 없이 구현)
class EmailSender:
    def send(self, to: str, message: str) -> bool:
        # 이메일 발송 로직
        return True

class SlackSender:
    def send(self, to: str, message: str) -> bool:
        # 슬랙 메시지 로직
        return True

# 고수준 모듈 (Protocol에 의존)
class OrderService:
    def __init__(self, notifier: NotificationSender):
        self._notifier = notifier
    
    def complete_order(self, order_id: str, user_email: str):
        # ...
        self._notifier.send(user_email, f"Order {order_id} completed!")

# 사용
service = OrderService(EmailSender())  # 또는 SlackSender()
```

### 예제 3: Generic Protocol

```python
from typing import Protocol, TypeVar, Generic

T = TypeVar("T")
ID = TypeVar("ID")

class Repository(Protocol[T, ID]):
    """Generic Repository Protocol"""
    
    async def get(self, id: ID) -> T | None: ...
    async def save(self, entity: T) -> T: ...
    async def delete(self, id: ID) -> bool: ...

# 구체 타입으로 사용
class UserRepository(Repository[UserEntity, int]):
    async def get(self, id: int) -> UserEntity | None: ...
    async def save(self, entity: UserEntity) -> UserEntity: ...
    async def delete(self, id: int) -> bool: ...
```

### 예제 4: @runtime_checkable

```python
from typing import Protocol, runtime_checkable

@runtime_checkable
class Closeable(Protocol):
    def close(self) -> None: ...

# 런타임 isinstance 체크 가능
class FileHandler:
    def close(self) -> None:
        print("Closing file")

handler = FileHandler()
print(isinstance(handler, Closeable))  # True!

# 사용 예
def cleanup(resource):
    if isinstance(resource, Closeable):
        resource.close()
```

**주의:** `@runtime_checkable`은 메서드 존재만 체크, 시그니처는 미검증

## mypy와 Protocol

```python
# mypy가 시그니처 불일치 감지
class Cache(Protocol):
    def get(self, key: str) -> str | None: ...

class BadCache:
    def get(self, key: int) -> str:  # 타입 불일치!
        return ""

def use(cache: Cache):
    ...

use(BadCache())  # mypy error: Argument 1 has incompatible type "BadCache"
```

## 흔한 실수

### ❌ Protocol에 구현 코드 포함
```python
class Repository(Protocol):
    def get(self, id: int):
        return self._db.get(id)  # ❌ Protocol은 인터페이스만!
```

### ✅ 추상 메서드만 정의
```python
class Repository(Protocol):
    def get(self, id: int) -> Entity | None: ...  # ✅ ... 만 사용
```

## 참고 자료

- [PEP 544 - Protocols: Structural subtyping](https://peps.python.org/pep-0544/)
- [mypy - Protocols and structural subtyping](https://mypy.readthedocs.io/en/stable/protocols.html)
- project-template: `apps/backend-core/backend_core/domain/*/ports.py`

---

# 4. Celery

## 학습 목표

이 기술을 배우면:
- 시간이 오래 걸리는 작업을 백그라운드로 처리
- 주기적인 작업 스케줄링 (Celery Beat)
- 분산 태스크 큐 구축
- 실패한 작업 재시도 전략 구현

## 사전 지식

- Python 기본
- Redis 또는 RabbitMQ 기초
- async/await 개념 (Celery는 동기지만 이해에 도움)

## 왜 백그라운드 작업이 필요한가?

### 문제: 동기 처리의 한계

```python
@app.post("/send-report")
def send_report(user_id: int):
    generate_pdf()      # 10초
    upload_to_s3()      # 5초
    send_email()        # 3초
    return {"status": "done"}  # 사용자는 18초 대기
```

### 해결: 비동기 백그라운드 처리

```python
@app.post("/send-report")
def send_report(user_id: int):
    task = generate_report_task.delay(user_id)  # 즉시 반환
    return {"task_id": task.id}  # 사용자는 즉시 응답 받음

@celery_app.task
def generate_report_task(user_id):
    generate_pdf()
    upload_to_s3()
    send_email()  # 백그라운드에서 실행
```

## Celery 아키텍처

```
┌─────────────────────────────────────────────────────────────────┐
│                        Celery Architecture                       │
│                                                                  │
│  ┌──────────┐     ┌───────────────┐     ┌──────────────────┐   │
│  │  Client  │────►│    Broker     │────►│     Worker       │   │
│  │ (FastAPI)│     │(Redis/RabbitMQ)│     │ (Celery Process) │   │
│  │          │     │               │     │                  │   │
│  │ task.    │     │  Message      │     │  Execute task    │   │
│  │ delay()  │     │  Queue        │     │  Return result   │   │
│  └──────────┘     └───────────────┘     └────────┬─────────┘   │
│       │                                          │              │
│       │           ┌───────────────┐              │              │
│       └──────────►│    Backend    │◄─────────────┘              │
│                   │   (Redis)     │                             │
│                   │ Store results │                             │
│                   └───────────────┘                             │
└─────────────────────────────────────────────────────────────────┘
```

### 구성 요소

| 컴포넌트 | 역할 | 예시 |
|---------|------|-----|
| **Client** | 태스크 발행 | FastAPI, Django |
| **Broker** | 메시지 큐 | Redis, RabbitMQ |
| **Worker** | 태스크 실행 | Celery Worker Process |
| **Backend** | 결과 저장 | Redis, PostgreSQL |

## Redis vs RabbitMQ 브로커

| 특성 | Redis | RabbitMQ |
|------|-------|----------|
| 설정 난이도 | 쉬움 | 중간 |
| 메시지 보장 | At-least-once | At-least-once (더 강력) |
| 용도 | 캐시 겸용 | 메시징 전용 |
| 메모리 사용 | 효율적 | 상대적 높음 |
| 모니터링 | Redis Commander | RabbitMQ Management |

project-template은 **Redis**를 Broker + Backend로 사용.

## project-template 분석

### 디렉토리 구조

```
apps/worker-jobs/
├── worker_jobs/
│   ├── app.py              # Celery app factory
│   ├── celery_worker.py    # Worker 엔트리포인트
│   ├── config.py           # Settings
│   ├── beat.py             # 스케줄 정의
│   ├── tasks/              # 태스크 모듈
│   │   └── report_tasks.py
│   ├── services/           # 비즈니스 로직
│   │   └── report_service.py
│   └── domain/             # 도메인 로직
│       └── reporting.py
└── tests/
```

### Celery App Factory (`app.py`)

```python
from celery import Celery
from celery.signals import worker_ready, task_prerun, task_failure

def create_celery_app() -> Celery:
    settings = get_settings()
    
    # OpenTelemetry 초기화
    init_telemetry(
        service_name=settings.app_name,
        otel_enabled=settings.otel_enabled,
        otel_endpoint=settings.otel_exporter_endpoint,
    )
    
    app = Celery(settings.app_name)
    
    # 설정 적용
    app.conf.update(settings.get_celery_config())
    
    # Beat 스케줄
    app.conf.beat_schedule = BEAT_SCHEDULE
    
    # 커스텀 Task 클래스
    app.Task = LoggingTask
    
    # 태스크 자동 발견
    app.autodiscover_tasks(["worker_jobs.tasks"])
    
    return app
```

### 태스크 정의 (`tasks/report_tasks.py`)

```python
from celery import Task, shared_task
from worker_jobs.services.report_service import generate_usage_report

@shared_task(bind=True, name="tasks.generate_usage_report")
def generate_usage_report_task(
    self: Task,
    user_id: str,
    values: Sequence[float],
) -> dict[str, Any]:
    """사용자 사용량 리포트 생성 태스크.
    
    - bind=True: self로 Task 인스턴스 접근
    - Celery 경계 레이어: retry, 로깅, 상태 관리
    - 실제 로직은 services/domain에 위임
    """
    logger.info("generate_usage_report_started", user_id=user_id, task_id=self.request.id)
    
    try:
        report = generate_usage_report(user_id=user_id, values=values)
        return {"status": "SUCCESS", "result": report}
    except Exception as exc:
        logger.error("generate_usage_report_failed", error=str(exc))
        # 재시도 예: self.retry(exc=exc, countdown=60)
        return {"status": "FAILURE", "error": str(exc)}
```

### Beat 스케줄 (`beat.py`)

```python
from datetime import timedelta
from celery.schedules import crontab

BEAT_SCHEDULE = {
    # 5분마다 실행
    "health-check-every-5-minutes": {
        "task": "tasks.health_check",
        "schedule": timedelta(minutes=5),
        "options": {"expires": 60},  # 60초 후 만료
    },
    
    # 매일 새벽 2시
    "cleanup-old-data-daily": {
        "task": "tasks.cleanup_old_data",
        "schedule": crontab(hour=2, minute=0),
        "kwargs": {"days_to_keep": 30},
    },
    
    # 1분마다
    "collect-metrics-every-minute": {
        "task": "tasks.collect_metrics",
        "schedule": timedelta(minutes=1),
    },
}
```

### 설정 (`config.py`)

```python
class Settings(WorkerConfig):
    celery_broker_url: str = Field(validation_alias="CELERY_BROKER_URL")
    celery_result_backend: str = Field(validation_alias="CELERY_RESULT_BACKEND")
    
    def get_celery_config(self) -> dict:
        return {
            "broker_url": self.celery_broker_url,
            "result_backend": self.celery_result_backend,
            "task_serializer": "json",
            "result_serializer": "json",
            "accept_content": ["json"],
            "timezone": "UTC",
            "task_track_started": True,
            "task_time_limit": 3600,  # 1시간
            "task_soft_time_limit": 3300,  # 55분
            "worker_prefetch_multiplier": 4,
        }
```

## 핸즈온 예제

### 예제 1: 간단한 태스크

```python
# tasks.py
from celery import shared_task

@shared_task
def add(x: int, y: int) -> int:
    return x + y

# 호출
result = add.delay(4, 6)  # 비동기 실행
print(result.get())  # 10 (결과 대기)
```

### 예제 2: 재시도 전략 (지수 백오프)

```python
@shared_task(
    bind=True,
    max_retries=3,
    autoretry_for=(ConnectionError, TimeoutError),
    retry_backoff=True,  # 지수 백오프: 1s, 2s, 4s...
    retry_backoff_max=600,  # 최대 10분
    retry_jitter=True,  # 랜덤 지터 추가
)
def send_email_task(self, to: str, subject: str, body: str):
    try:
        send_email(to, subject, body)
    except TemporaryError as exc:
        # 수동 재시도
        self.retry(exc=exc, countdown=60)  # 60초 후 재시도
```

### 예제 3: 태스크 체이닝

```python
from celery import chain, group, chord

# 순차 실행 (chain)
workflow = chain(
    download_data.s(url),
    process_data.s(),
    upload_results.s(destination),
)
workflow.delay()

# 병렬 실행 (group)
parallel = group(
    process_chunk.s(chunk) for chunk in chunks
)
parallel.delay()

# 병렬 후 집계 (chord)
workflow = chord(
    group(process_item.s(item) for item in items),
    aggregate_results.s()
)
workflow.delay()
```

### 예제 4: 주기적 태스크

```python
# beat.py
BEAT_SCHEDULE = {
    # 매 시간 30분에 실행
    "hourly-report": {
        "task": "tasks.generate_hourly_report",
        "schedule": crontab(minute=30),
    },
    
    # 매주 월요일 오전 9시
    "weekly-summary": {
        "task": "tasks.send_weekly_summary",
        "schedule": crontab(hour=9, minute=0, day_of_week=1),
    },
}

# 실행
# celery -A worker_jobs.app beat -l info
```

## Worker 실행

```bash
# Worker 시작
celery -A worker_jobs.celery_worker worker -l info

# Beat 시작 (스케줄러)
celery -A worker_jobs.celery_worker beat -l info

# Worker + Beat 동시
celery -A worker_jobs.celery_worker worker -B -l info

# 특정 큐만 처리
celery -A worker_jobs.celery_worker worker -Q high_priority,default -l info
```

## 에러 핸들링

### Dead Letter Queue (DLQ)

실패한 태스크를 별도 큐로 이동:

```python
app.conf.task_reject_on_worker_lost = True
app.conf.task_acks_late = True

# 실패 시그널 핸들링
@task_failure.connect
def handle_task_failure(sender, task_id, exception, **kwargs):
    # DLQ에 저장하거나 알림 발송
    logger.error(f"Task {task_id} failed: {exception}")
    store_to_dlq(task_id, exception)
```

## 흔한 실수

### ❌ 태스크에서 무거운 객체 전달
```python
@shared_task
def process_user(user: User):  # ❌ ORM 객체 직렬화 문제
    ...
```

### ✅ ID만 전달하고 태스크에서 조회
```python
@shared_task
def process_user(user_id: int):  # ✅
    user = User.objects.get(id=user_id)
    ...
```

## 참고 자료

- [Celery 공식 문서](https://docs.celeryq.dev/)
- project-template: `apps/worker-jobs/`

---

# 5. OpenTelemetry

## 학습 목표

이 기술을 배우면:
- 분산 시스템에서 요청 흐름 추적 (Distributed Tracing)
- 로그-트레이스 연동으로 디버깅 효율화
- 메트릭 수집 및 모니터링
- 서비스 간 성능 병목 파악

## 사전 지식

- 마이크로서비스 아키텍처 기본
- HTTP 요청/응답 흐름
- 로깅 기초

## 왜 분산 트레이싱이 필요한가?

### 문제: 마이크로서비스 디버깅

```
User → API Gateway → Auth Service → User Service → DB
                  → Order Service → Payment Service → External API
```

- "주문이 느려요" → 어디서 느린 거지?
- "에러가 났어요" → 어느 서비스에서?
- 로그를 보니까 서비스마다 따로 → 연결이 안 됨

### 해결: 분산 트레이싱

```
┌────────────────────────────────────────────────────────────────┐
│  Trace ID: abc123                                              │
│  ├── Span: API Gateway (50ms)                                  │
│  │   └── Span: Auth Service (10ms)                             │
│  │   └── Span: Order Service (35ms)  ← 여기가 느림!            │
│  │       └── Span: Payment Service (30ms)                      │
│  │           └── Span: External API (25ms)                     │
└────────────────────────────────────────────────────────────────┘
```

모든 서비스가 같은 Trace ID를 공유 → 전체 흐름 파악 가능!

## Observability의 3 Pillars

| Pillar | 질문 | 도구 |
|--------|------|------|
| **Traces** | "무슨 일이 일어났나?" | Jaeger, Zipkin |
| **Metrics** | "얼마나 많이/빠르게?" | Prometheus, Grafana |
| **Logs** | "왜 그런 일이?" | ELK, Loki |

OpenTelemetry는 3가지 모두 표준화!

## OpenTelemetry vs Jaeger vs Zipkin

| 도구 | 역할 |
|------|------|
| **OpenTelemetry** | 데이터 수집 표준 (SDK, API) |
| **Jaeger** | 트레이스 저장 및 시각화 |
| **Zipkin** | 트레이스 저장 및 시각화 (Jaeger 대안) |

OpenTelemetry로 데이터 수집 → Jaeger에서 시각화

## 핵심 개념

### Trace
- 하나의 요청에 대한 전체 여정
- 고유한 Trace ID

### Span
- Trace 내의 개별 작업 단위
- 시작 시간, 종료 시간, 속성, 이벤트 포함

### Context Propagation
- 서비스 간 Trace ID 전달
- HTTP 헤더로 전파: `traceparent: 00-{trace_id}-{span_id}-01`

## project-template 분석

### OTEL Collector 설정 (`otel-collector-config.yaml`)

```yaml
receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 0.0.0.0:4317
      http:
        endpoint: 0.0.0.0:4318

processors:
  batch:
    timeout: 1s
    send_batch_size: 1024
  memory_limiter:
    limit_mib: 512

exporters:
  otlp/jaeger:
    endpoint: jaeger:4317
    tls:
      insecure: true
  prometheus:
    endpoint: "0.0.0.0:8889"

service:
  pipelines:
    traces:
      receivers: [otlp]
      processors: [memory_limiter, batch]
      exporters: [otlp/jaeger]
    metrics:
      receivers: [otlp]
      processors: [memory_limiter, batch]
      exporters: [prometheus]
```

### Tracing 초기화 (`shared_utils/telemetry/tracing.py`)

```python
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

def init_tracing(config: OTelConfig) -> TracerProvider | None:
    if not config.enabled:
        return None
    
    # 리소스 설정 (서비스 이름)
    resource = Resource.create({SERVICE_NAME: config.service_name})
    
    # 샘플러 설정
    sampler = ParentBasedTraceIdRatio(config.sampler_ratio)
    
    # TracerProvider 생성
    provider = TracerProvider(resource=resource, sampler=sampler)
    
    # OTLP Exporter 추가
    exporter = OTLPSpanExporter(endpoint=config.otlp_endpoint)
    provider.add_span_processor(BatchSpanProcessor(exporter))
    
    # 글로벌 설정
    trace.set_tracer_provider(provider)
    
    return provider
```

### 자동 계측 (`backend_core/telemetry.py`)

```python
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.instrumentation.redis import RedisInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor

def init_telemetry(...) -> bool:
    # 공통 tracing 초기화
    provider = init_tracing(config)
    
    # 자동 계측 (Auto-Instrumentation)
    SQLAlchemyInstrumentor().instrument()
    RedisInstrumentor().instrument()
    HTTPXClientInstrumentor().instrument()
    
    return True

def instrument_app(app: FastAPI, *, otel_enabled: bool):
    if not otel_enabled:
        return
    
    FastAPIInstrumentor.instrument_app(
        app,
        excluded_urls="health,ready,metrics",  # 헬스체크 제외
    )
```

### 로그-트레이스 연동 (`telemetry/logging_processor.py`)

```python
from opentelemetry import trace

def add_otel_trace_context(logger, method_name, event_dict):
    """Structlog 프로세서: 로그에 trace_id, span_id 추가"""
    span = trace.get_current_span()
    if span and span.is_recording():
        ctx = span.get_span_context()
        event_dict["trace_id"] = format(ctx.trace_id, "032x")
        event_dict["span_id"] = format(ctx.span_id, "016x")
    return event_dict

# 로그 출력 예시
# {"event": "user_created", "user_id": 123, "trace_id": "abc123...", "span_id": "def456..."}
```

## 핸즈온 예제

### 예제 1: 자동 계측 적용

```python
# main.py
from fastapi import FastAPI
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

app = FastAPI()

# 자동 계측 적용
FastAPIInstrumentor.instrument_app(app)

@app.get("/users/{user_id}")
async def get_user(user_id: int):
    # 자동으로 Span 생성됨
    return {"user_id": user_id}
```

### 예제 2: 수동 Span 생성

```python
from opentelemetry import trace

tracer = trace.get_tracer(__name__)

async def process_order(order_id: str):
    # 커스텀 Span 생성
    with tracer.start_as_current_span("process_order") as span:
        span.set_attribute("order_id", order_id)
        
        # 하위 Span
        with tracer.start_as_current_span("validate_order"):
            validate(order_id)
        
        with tracer.start_as_current_span("charge_payment"):
            charge(order_id)
        
        span.add_event("order_completed")
```

### 예제 3: 서비스 간 Trace 전파

```python
import httpx
from opentelemetry.propagate import inject

async def call_external_service(url: str):
    headers = {}
    inject(headers)  # traceparent 헤더 주입
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)
    
    return response.json()
```

## Docker Compose 설정

```yaml
# compose/stacks/observability.yaml
services:
  otel-collector:
    image: otel/opentelemetry-collector:latest
    volumes:
      - ../infra/otel-collector-config.yaml:/etc/otelcol/config.yaml
    ports:
      - "4317:4317"  # OTLP gRPC
      - "4318:4318"  # OTLP HTTP

  jaeger:
    image: jaegertracing/all-in-one:latest
    ports:
      - "16686:16686"  # UI
      - "4317:4317"    # OTLP gRPC
```

## Jaeger UI 사용법

1. `http://localhost:16686` 접속
2. Service 선택 → Find Traces
3. 트레이스 클릭 → Span 상세 보기
4. 느린 Span 확인 (빨간색)

## 참고 자료

- [OpenTelemetry 공식 문서](https://opentelemetry.io/docs/)
- [OpenTelemetry Python](https://opentelemetry-python.readthedocs.io/)
- project-template: `compose/infra/otel-collector-config.yaml`

---

# 6. Alembic

## 학습 목표

이 기술을 배우면:
- DB 스키마 변경을 코드로 관리 (Version Control)
- 팀원 간 스키마 동기화
- 프로덕션 안전한 마이그레이션 적용
- 롤백 전략 수립

## 사전 지식

- SQLAlchemy 기본
- SQL DDL (CREATE, ALTER, DROP)
- Git 기본

## 왜 DB 마이그레이션 도구가 필요한가?

### 문제: 수동 스키마 관리

```sql
-- 개발자 A: 컬럼 추가
ALTER TABLE users ADD COLUMN phone VARCHAR(20);

-- 개발자 B: 같은 테이블 수정 (충돌!)
ALTER TABLE users ADD COLUMN address TEXT;

-- 프로덕션: "어떤 ALTER가 적용됐지?"
```

### 해결: 마이그레이션 파일로 버전 관리

```
migrations/versions/
├── 001_create_users.py      # 최초 테이블
├── 002_add_phone_column.py  # A가 추가
├── 003_add_address.py       # B가 추가
└── 004_add_index.py         # 인덱스 추가
```

각 파일이 Git에 커밋 → 히스토리 추적, 롤백 가능!

## Alembic 기본 구조

```
packages/shared-data/
├── alembic.ini              # 설정 파일
└── migrations/
    ├── env.py               # 마이그레이션 환경 설정
    ├── script.py.mako       # 마이그레이션 템플릿
    └── versions/            # 마이그레이션 파일들
        └── xxxx_initial.py
```

### `alembic.ini` 주요 설정

```ini
[alembic]
script_location = %(here)s/migrations
prepend_sys_path = .

# DB URL은 env.py에서 환경변수로 설정
# sqlalchemy.url = postgresql+asyncpg://...
```

### `env.py` 핵심 코드

```python
from alembic import context
from shared_data.dynamic_import import auto_discover_models_from_apps
from shared_data.models.rdb import Base

# 모든 앱에서 모델 자동 발견
auto_discover_models_from_apps(Base)

# DB URL 환경변수에서 로드
database_url = os.getenv("POSTGRES_URL")
if database_url:
    config.set_main_option("sqlalchemy.url", database_url)

# 타겟 메타데이터
target_metadata = Base.metadata
```

## project-template의 동적 모델 탐지

```python
# shared_data/dynamic_import.py
def auto_discover_models_from_apps(base: type[DeclarativeBase]):
    """apps/*/models/rdb/*.py 에서 모델 자동 발견"""
    
    # 프로젝트 루트 찾기
    project_root = find_project_root()
    
    # apps/ 디렉토리 스캔
    for app_dir in (project_root / "apps").iterdir():
        models_dir = app_dir / "models" / "rdb"
        if models_dir.exists():
            for py_file in models_dir.glob("*.py"):
                # 모델 import하여 Base.metadata에 등록
                import_module_models(py_file)
```

**장점:**
- 새 앱 추가 시 env.py 수정 불필요
- 모든 앱의 모델이 자동으로 autogenerate에 포함

## 핸즈온 예제

### 예제 1: 첫 마이그레이션 생성

```bash
# 환경 변수 설정
export POSTGRES_URL="postgresql+asyncpg://user:pass@localhost/db"

# 현재 모델 기준으로 마이그레이션 생성
alembic revision --autogenerate -m "initial"

# 적용
alembic upgrade head
```

### 예제 2: 컬럼 추가

```python
# models/user.py 수정
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String)
    phone = Column(String(20))  # 새 컬럼 추가

# 마이그레이션 생성
# alembic revision --autogenerate -m "add_phone_column"
```

생성된 파일:
```python
# migrations/versions/xxxx_add_phone_column.py
def upgrade():
    op.add_column('users', sa.Column('phone', sa.String(20)))

def downgrade():
    op.drop_column('users', 'phone')
```

### 예제 3: 데이터 마이그레이션

```python
# migrations/versions/xxxx_migrate_status.py
from alembic import op
import sqlalchemy as sa

def upgrade():
    # 1. 새 컬럼 추가
    op.add_column('tasks', sa.Column('status_new', sa.String(20)))
    
    # 2. 데이터 변환
    op.execute("""
        UPDATE tasks 
        SET status_new = CASE 
            WHEN status = 0 THEN 'PENDING'
            WHEN status = 1 THEN 'RUNNING'
            ELSE 'UNKNOWN'
        END
    """)
    
    # 3. 기존 컬럼 삭제
    op.drop_column('tasks', 'status')
    
    # 4. 이름 변경
    op.alter_column('tasks', 'status_new', new_column_name='status')

def downgrade():
    # 역순으로 롤백
    ...
```

### 예제 4: 롤백

```bash
# 현재 상태 확인
alembic current

# 한 단계 롤백
alembic downgrade -1

# 특정 버전으로 롤백
alembic downgrade abc123

# 처음으로 롤백
alembic downgrade base
```

## Autogenerate의 한계

### 감지되는 것 ✅
- 테이블 생성/삭제
- 컬럼 추가/삭제
- 인덱스 생성/삭제
- 외래키 변경

### 감지 안 되는 것 ❌
- 테이블/컬럼 이름 변경 (삭제 + 생성으로 인식)
- 데이터 마이그레이션
- 복잡한 제약 조건

**해결:** 수동으로 마이그레이션 파일 작성

## 프로덕션 배포 전략

### 1. 배포 전 검토
```bash
# SQL 미리 보기 (실행 안 함)
alembic upgrade head --sql > migration.sql
```

### 2. 단계적 적용
```bash
# 한 버전씩 적용
alembic upgrade +1

# 상태 확인
alembic current
```

### 3. 롤백 계획 수립
- 모든 마이그레이션에 `downgrade()` 구현
- 롤백 테스트 필수

## 브랜치 병합 시 충돌 해결

```bash
# 충돌 발생 시
alembic merge heads -m "merge_branches"

# 또는 수동으로 down_revision 수정
```

## 참고 자료

- [Alembic 공식 문서](https://alembic.sqlalchemy.org/)
- project-template: `packages/shared-data/migrations/`

---

# 7. Testcontainers

## 학습 목표

이 기술을 배우면:
- 실제 DB로 통합 테스트 (Mock 없이)
- 테스트 환경 격리
- CI/CD에서 일관된 테스트 환경

## 사전 지식

- Docker 기본
- pytest 기본
- SQLAlchemy 기초

## 왜 테스트용 실제 DB가 필요한가?

### Mock의 한계

```python
# Mock으로 테스트
def test_create_user():
    mock_session = Mock()
    mock_session.add = Mock()
    mock_session.commit = Mock()
    
    create_user(mock_session, "test@test.com")
    
    mock_session.add.assert_called_once()  # 호출은 됐지만...
    # 실제 DB 동작과 다를 수 있음!
```

### 실제 DB 테스트의 장점

```python
# Testcontainers로 실제 PostgreSQL
def test_create_user(postgres_session):
    user = create_user(postgres_session, "test@test.com")
    
    # 실제 DB에서 조회!
    found = postgres_session.query(User).filter_by(email="test@test.com").first()
    assert found.id == user.id
```

## Mock vs Fake vs Real DB

| 방식 | 장점 | 단점 |
|------|------|------|
| **Mock** | 빠름, 간단 | 실제 동작과 다를 수 있음 |
| **Fake (In-Memory)** | 빠름 | 일부 기능 미지원 (트랜잭션 등) |
| **Real (Testcontainers)** | 실제와 동일 | 상대적 느림 |

## project-template 분석

### PostgreSQL 컨테이너 (`conftest.py`)

```python
import pytest
from testcontainers.postgres import PostgresContainer
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

@pytest.fixture(scope="session")
def postgres_container():
    """세션 스코프: 전체 테스트에서 컨테이너 재사용"""
    with PostgresContainer("postgres:16-alpine", driver="asyncpg") as postgres:
        yield postgres
    # 테스트 끝나면 자동 정리

@pytest_asyncio.fixture(scope="session")
async def postgres_engine(postgres_container):
    """NullPool로 연결 충돌 방지"""
    engine = create_async_engine(
        postgres_container.get_connection_url(),
        poolclass=NullPool,  # 테스트용: 연결 풀 미사용
    )
    
    # 테이블 생성
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    await engine.dispose()
```

### Redis 컨테이너 (Celery 테스트용)

```python
# worker-jobs/tests/integration/conftest.py
from testcontainers.redis import RedisContainer

@pytest.fixture(scope="session")
def redis_container():
    with RedisContainer("redis:7-alpine") as redis:
        yield redis

@pytest.fixture(scope="session")
def celery_app(redis_container):
    host = redis_container.get_container_host_ip()
    port = redis_container.get_exposed_port(6379)
    
    broker_url = f"redis://{host}:{port}/1"
    backend_url = f"redis://{host}:{port}/2"
    
    # 환경 변수 설정 후 Celery 앱 생성
    with patch.dict(os.environ, {"CELERY_BROKER_URL": broker_url, ...}):
        app = create_celery_app()
    
    app.conf.task_always_eager = True  # 동기 실행
    return app
```

### DB 정리 Fixture

```python
@pytest_asyncio.fixture(autouse=True)
async def clean_database(request, postgres_engine):
    """각 테스트 후 테이블 TRUNCATE"""
    if "db" not in request.keywords:
        yield
        return
    
    yield  # 테스트 실행
    
    # 정리
    async with postgres_engine.begin() as conn:
        table_names = [t.name for t in Base.metadata.sorted_tables]
        if table_names:
            await conn.execute(
                text(f"TRUNCATE TABLE {', '.join(table_names)} RESTART IDENTITY CASCADE")
            )
```

## 핸즈온 예제

### 예제 1: 기본 PostgreSQL 테스트

```python
import pytest
from testcontainers.postgres import PostgresContainer

@pytest.fixture(scope="module")
def postgres():
    with PostgresContainer("postgres:16") as pg:
        yield pg

def test_connection(postgres):
    url = postgres.get_connection_url()
    engine = create_engine(url)
    
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        assert result.scalar() == 1
```

### 예제 2: Repository 통합 테스트

```python
@pytest.mark.db
async def test_create_and_get_user(postgres_session):
    repo = SqlAlchemyUserRepository(postgres_session)
    
    # Create
    user = UserEntity(id=None, email="test@test.com", name="Test")
    created = await repo.create(user)
    
    assert created.id is not None
    
    # Get
    found = await repo.get_by_id(created.id)
    assert found.email == "test@test.com"
```

### 예제 3: 여러 컨테이너 동시 실행

```python
@pytest.fixture(scope="session")
def containers():
    with PostgresContainer() as pg, RedisContainer() as redis:
        yield {"postgres": pg, "redis": redis}

def test_integration(containers):
    pg_url = containers["postgres"].get_connection_url()
    redis_host = containers["redis"].get_container_host_ip()
    # 통합 테스트
```

### 예제 4: Fixture 스코프 관리

```python
# session: 전체 테스트에서 공유 (빠름)
@pytest.fixture(scope="session")
def postgres_container(): ...

# function: 각 테스트마다 새로 생성 (격리)
@pytest.fixture(scope="function")
def fresh_db(): ...

# module: 파일 단위로 공유
@pytest.fixture(scope="module")
def module_db(): ...
```

## CI/CD (GitHub Actions)

```yaml
# .github/workflows/test.yml
jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      # Testcontainers가 자동으로 관리하므로 별도 설정 불필요!
      # Docker-in-Docker 설정만 필요
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Run tests
        run: pytest tests/
        env:
          DOCKER_HOST: unix:///var/run/docker.sock
```

## 참고 자료

- [Testcontainers Python](https://testcontainers-python.readthedocs.io/)
- project-template: `apps/backend-core/tests/conftest.py`

---

# 8. Kubernetes

## 학습 목표

이 기술을 배우면:
- 컨테이너화된 애플리케이션 배포/관리
- 자동 스케일링, 자가 치유
- 선언적 인프라 관리

## 사전 지식

- Docker 기본
- YAML 문법
- 네트워킹 기초

## 왜 컨테이너 오케스트레이션이 필요한가?

### Docker Compose의 한계

| 기능 | Docker Compose | Kubernetes |
|------|---------------|------------|
| 멀티 호스트 | ❌ | ✅ |
| 자동 스케일링 | ❌ | ✅ |
| 롤링 업데이트 | 제한적 | ✅ |
| 자가 치유 | ❌ | ✅ |
| 서비스 디스커버리 | 제한적 | ✅ |

## 핵심 오브젝트

```
┌─────────────────────────────────────────────────────────────────┐
│                         Cluster                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                  Namespace: dev                          │    │
│  │                                                          │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │    │
│  │  │  Deployment  │  │   Service    │  │   Ingress    │   │    │
│  │  │              │  │              │  │              │   │    │
│  │  │ ┌──────────┐ │  │  ClusterIP   │  │  외부 트래픽  │   │    │
│  │  │ │   Pod    │◄├──┤  내부 통신   │◄─┤  → 내부로    │   │    │
│  │  │ │┌────────┐│ │  │              │  │              │   │    │
│  │  │ ││Container│ │  └──────────────┘  └──────────────┘   │    │
│  │  │ │└────────┘│ │                                        │    │
│  │  │ └──────────┘ │  ┌──────────────┐  ┌──────────────┐   │    │
│  │  └──────────────┘  │  ConfigMap   │  │    Secret    │   │    │
│  │                    │   설정값      │  │   민감 정보   │   │    │
│  │                    └──────────────┘  └──────────────┘   │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
```

### 오브젝트 역할

| 오브젝트 | 역할 | 비유 |
|---------|------|------|
| **Pod** | 컨테이너 실행 단위 | 컨테이너 박스 |
| **Deployment** | Pod 관리 (복제, 업데이트) | Pod 관리자 |
| **Service** | Pod 네트워크 엔드포인트 | 내부 전화번호 |
| **Ingress** | 외부 → Service 라우팅 | 외부 게이트웨이 |
| **ConfigMap** | 설정값 저장 | 설정 파일 |
| **Secret** | 민감 정보 저장 | 금고 |

## project-template Deployment 분석

```yaml
# ops/helm/apps/backend-core/templates/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ include "backend-core.fullname" . }}
spec:
  replicas: {{ .Values.replicaCount }}
  selector:
    matchLabels:
      {{- include "backend-core.selectorLabels" . | nindent 6 }}
  template:
    spec:
      containers:
        - name: {{ .Chart.Name }}
          image: {{ include "backend-core.image" . }}
          ports:
            - containerPort: {{ .Values.service.port }}
          envFrom:
            - configMapRef:
                name: {{ include "backend-core.fullname" . }}-config
            - secretRef:
                name: {{ include "backend-core.fullname" . }}-secrets
          livenessProbe:
            httpGet:
              path: /health
              port: http
            initialDelaySeconds: 10
          readinessProbe:
            httpGet:
              path: /health
              port: http
            initialDelaySeconds: 5
          resources:
            requests:
              cpu: 100m
              memory: 256Mi
            limits:
              cpu: 500m
              memory: 512Mi
```

### 헬스체크: livenessProbe vs readinessProbe

| Probe | 실패 시 | 용도 |
|-------|--------|------|
| **livenessProbe** | Pod 재시작 | "살아있는가?" |
| **readinessProbe** | 트래픽 제외 | "준비됐는가?" |

## 핸즈온 예제

### 예제 1: kind 클러스터 생성

```bash
# kind 설치
brew install kind

# 클러스터 생성
kind create cluster --name dev

# 확인
kubectl cluster-info
```

### 예제 2: 간단한 앱 배포

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hello-app
spec:
  replicas: 2
  selector:
    matchLabels:
      app: hello
  template:
    metadata:
      labels:
        app: hello
    spec:
      containers:
        - name: hello
          image: nginx:alpine
          ports:
            - containerPort: 80

---
# service.yaml
apiVersion: v1
kind: Service
metadata:
  name: hello-service
spec:
  selector:
    app: hello
  ports:
    - port: 80
      targetPort: 80
```

```bash
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
kubectl get pods
```

### 예제 3: ConfigMap으로 설정 주입

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
data:
  APP_NAME: "my-app"
  LOG_LEVEL: "INFO"

---
# Deployment에서 사용
envFrom:
  - configMapRef:
      name: app-config
```

### 예제 4: 스케일링 및 롤백

```bash
# 스케일 아웃
kubectl scale deployment hello-app --replicas=5

# 이미지 업데이트 (롤링 업데이트)
kubectl set image deployment/hello-app hello=nginx:1.19

# 롤백
kubectl rollout undo deployment/hello-app

# 히스토리 확인
kubectl rollout history deployment/hello-app
```

## kubectl 필수 명령어

```bash
# 조회
kubectl get pods
kubectl get deployments
kubectl get services
kubectl get all -n namespace

# 상세 정보
kubectl describe pod <pod-name>
kubectl logs <pod-name>
kubectl logs -f <pod-name>  # 실시간

# 적용/삭제
kubectl apply -f manifest.yaml
kubectl delete -f manifest.yaml

# 디버깅
kubectl exec -it <pod-name> -- /bin/sh
kubectl port-forward svc/my-service 8080:80
```

## 참고 자료

- [Kubernetes 공식 문서](https://kubernetes.io/docs/)
- [kind - Kubernetes in Docker](https://kind.sigs.k8s.io/)
- project-template: `ops/helm/apps/*/templates/`

---

# 9. Helm

## 학습 목표

이 기술을 배우면:
- Kubernetes 리소스를 템플릿화
- 환경별 설정 분리
- 재사용 가능한 Chart 작성

## 핵심 개념

```
Helm Chart = 템플릿 + 값 → Kubernetes Manifest

ops/helm/apps/backend-core/
├── Chart.yaml           # 차트 메타데이터
├── values.yaml          # 기본값
├── values.dev.yaml      # dev 오버라이드
├── values.prod.yaml     # prod 오버라이드
└── templates/           # 템플릿들
    ├── deployment.yaml
    ├── service.yaml
    └── configmap.yaml
```

## project-template values.yaml 분석

```yaml
# ops/helm/apps/backend-core/values.yaml
global:
  imageRegistry: ghcr.io
  imagePrefix: woodsection

image:
  repository: backend-core
  tag: ""  # CI가 업데이트
  pullPolicy: IfNotPresent

replicaCount: 1

service:
  type: ClusterIP
  port: 8080

ingress:
  enabled: true
  hosts:
    - host: api.local
      paths:
        - path: /
          pathType: Prefix

resources:
  requests:
    cpu: 100m
    memory: 256Mi
  limits:
    cpu: 500m
    memory: 512Mi

config:
  APP_NAME: "backend-core"
  LOG_LEVEL: INFO
```

## 템플릿 문법

```yaml
# templates/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ include "backend-core.fullname" . }}
  labels:
    {{- include "backend-core.labels" . | nindent 4 }}
spec:
  replicas: {{ .Values.replicaCount }}
  template:
    spec:
      containers:
        - name: {{ .Chart.Name }}
          image: {{ .Values.global.imageRegistry }}/{{ .Values.global.imagePrefix }}/{{ .Values.image.repository }}:{{ .Values.image.tag }}
          {{- with .Values.resources }}
          resources:
            {{- toYaml . | nindent 12 }}
          {{- end }}
```

## 핸즈온

### Helm 설치 및 기본 명령어

```bash
# 설치
brew install helm

# 차트 렌더링 (미리보기)
helm template my-release ./chart

# 설치
helm install my-release ./chart -f values.yaml

# 업그레이드
helm upgrade my-release ./chart -f values.yaml

# 롤백
helm rollback my-release 1
```

## 참고 자료

- [Helm 공식 문서](https://helm.sh/docs/)
- project-template: `ops/helm/`

---

# 10. ArgoCD

## 학습 목표

이 기술을 배우면:
- GitOps 기반 CD 구축
- Git 변경 → 자동 배포
- 멀티 환경 관리

## 왜 GitOps가 필요한가?

```
전통적 CD:  CI → kubectl apply → Cluster (Push)
GitOps:     Git → ArgoCD → Cluster (Pull)
```

**GitOps 장점:**
- Git = 진실의 원천 (모든 변경 추적)
- 롤백 = git revert
- CI에 클러스터 접근 권한 불필요

## App-of-Apps 패턴

project-template은 **App-of-Apps** 패턴 사용:

```
Root App (project-template-nonprod-root)
    │
    ├── backend-core-dev (Application)
    ├── frontend-console-dev (Application)
    ├── worker-jobs-dev (Application)
    └── postgresql-dev (Application)
```

### Root App 정의

```yaml
# deploy/argocd/root-apps/kind-nonprod/project-template.yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: project-template-nonprod-root
  namespace: argocd
spec:
  project: project-template-nonprod
  source:
    repoURL: git@github.com:woodsection/project-template.git
    targetRevision: develop
    path: deploy/argocd/clusters/kind-nonprod/project-template
    directory:
      recurse: true  # 하위 모든 YAML 적용
  destination:
    server: https://kubernetes.default.svc
    namespace: argocd
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
```

## Sync Wave - 배포 순서

```
Wave -2: 인프라 시크릿 (postgresql-secrets)
Wave -1: 인프라 Helm + 앱 시크릿
Wave  0: 앱 Helm
```

```yaml
metadata:
  annotations:
    argocd.argoproj.io/sync-wave: "-1"  # 먼저 배포
```

## 핸즈온

### ArgoCD 설치

```bash
# 네임스페이스 생성
kubectl create namespace argocd

# ArgoCD 설치
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# 비밀번호 확인
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d

# UI 접속
kubectl port-forward svc/argocd-server -n argocd 8080:443
# https://localhost:8080
```

## 참고 자료

- [ArgoCD 공식 문서](https://argo-cd.readthedocs.io/)
- project-template: `deploy/argocd/`

---

# 11. SOPS

## 학습 목표

이 기술을 배우면:
- 시크릿을 암호화해서 Git에 안전하게 저장
- GitOps 워크플로우에서 시크릿 관리
- 환경별 키 분리

## 왜 시크릿을 Git에 저장하는가?

### 문제: 외부 시크릿 관리

```
Git (코드) ─────────────────► Kubernetes
                   ↑
           외부 시크릿 저장소 (Vault, AWS SM)
```

- GitOps 원칙 위반 (Git 외부에 상태 존재)
- 추가 인프라 필요
- 변경 이력 추적 어려움

### 해결: SOPS로 암호화

```
Git (암호화된 시크릿) ──► ArgoCD + KSOPS ──► Kubernetes (평문 Secret)
```

## SOPS + age 동작 원리

```
평문 YAML          암호화              암호화된 YAML
┌───────────┐     ┌───────┐          ┌───────────────┐
│ password: │ ──► │ SOPS  │ ──────►  │ password:     │
│ "abc123"  │     │ + age │          │ ENC[AES256...]│
└───────────┘     └───────┘          └───────────────┘
                  공개키로 암호화       Git에 커밋 OK!
```

## project-template SOPS 설정

```yaml
# ops/sops/.sops.yaml
creation_rules:
  # dev 환경
  - path_regex: 'ops/secrets/dev/.*\.yaml$'
    age: age1r3z84qd0vmym6uu3h923cymadeeetm8swkn5e3u0eemqvpdwf5xsrhtc23
  
  # prod 환경 (다른 키!)
  - path_regex: 'ops/secrets/prod/.*\.yaml$'
    age: age1djp3xemnlx538hxms07gevjn3dnd80wp6xgq3ykhcza4tur3kuzqrdf2c9
```

## 핸즈온

### 키 생성

```bash
# age 키 생성
age-keygen -o ~/.sops/keys/dev.agekey
# Public key: age1r3z...

# 공개키 → .sops.yaml에 등록
# 비밀키 → 안전하게 보관 (절대 커밋 금지!)
```

### 암호화/복호화

```bash
# 환경 변수 설정
export SOPS_AGE_KEY_FILE=~/.sops/keys/dev.agekey

# 암호화
sops -e secret.yaml > secret.enc.yaml

# 복호화 (확인용)
sops -d secret.enc.yaml

# 편집 (복호화 → 편집 → 재암호화)
sops secret.enc.yaml
```

## 참고 자료

- [SOPS GitHub](https://github.com/getsops/sops)
- [age encryption](https://github.com/FiloSottile/age)
- project-template: `ops/sops/`, `docs/infrastructure/05-secrets-sops.md`

---

# 추가 실무 권장 파트

## Hexagonal Architecture
- **Event-Driven Architecture**: 도메인 이벤트 발행/구독
- **Feature Flag**: 기능 토글 패턴
- **Anti-Corruption Layer**: 외부 시스템 격리

## Repository Pattern
- **Specification Pattern**: 복잡한 쿼리 조건 캡슐화
- **Unit of Work**: 다중 Repository 트랜잭션

## Celery
- **Priority Queue**: 우선순위 큐 구현
- **Rate Limiting**: 태스크 속도 제한
- **Canvas**: 복잡한 워크플로우 (chain, chord, group)

## OpenTelemetry
- **Custom Metrics**: 비즈니스 메트릭 수집
- **Baggage**: 컨텍스트 전파
- **Exemplar**: 메트릭-트레이스 연결

## Kubernetes
- **HPA (Horizontal Pod Autoscaler)**: 자동 스케일링
- **PDB (Pod Disruption Budget)**: 가용성 보장
- **Network Policy**: 네트워크 격리

## ArgoCD
- **ApplicationSet**: 동적 Application 생성
- **Notification**: Slack/Email 알림
- **Image Updater**: 이미지 태그 자동 업데이트

---

이 가이드는 project-template 코드베이스를 기반으로 작성되었습니다.
실제 코드를 참조하며 학습하시면 더 효과적입니다.
