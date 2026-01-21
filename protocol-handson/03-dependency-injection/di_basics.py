"""
Dependency Injection Basics with Protocol

Demonstrates:
- Constructor injection
- Method injection
- Protocol as interface definition
"""

from typing import Protocol, Optional
from dataclasses import dataclass
from datetime import datetime


# ============================================================
# Part 1: Basic Dependency Injection
# ============================================================

# Define interfaces with Protocol
class Logger(Protocol):
    def log(self, message: str) -> None: ...


class Database(Protocol):
    def query(self, sql: str) -> list[dict]: ...
    def execute(self, sql: str) -> int: ...


# Implementations
class ConsoleLogger:
    """Logs to console"""
    def log(self, message: str) -> None:
        print(f"[LOG] {message}")


class FileLogger:
    """Logs to file"""
    def __init__(self, filename: str):
        self.filename = filename
    
    def log(self, message: str) -> None:
        with open(self.filename, "a") as f:
            f.write(f"{datetime.now()}: {message}\n")


class InMemoryDatabase:
    """In-memory database for testing"""
    def __init__(self):
        self._data: list[dict] = []
    
    def query(self, sql: str) -> list[dict]:
        # Simplified - just returns all data
        return self._data
    
    def execute(self, sql: str) -> int:
        # Simplified - adds a dummy record
        self._data.append({"sql": sql})
        return 1


# Service using injected dependencies
class UserService:
    """
    Service that depends on Logger and Database.
    Dependencies are injected via constructor.
    """
    
    def __init__(self, logger: Logger, db: Database):
        self.logger = logger
        self.db = db
    
    def get_all_users(self) -> list[dict]:
        self.logger.log("Fetching all users")
        return self.db.query("SELECT * FROM users")
    
    def create_user(self, name: str) -> None:
        self.logger.log(f"Creating user: {name}")
        self.db.execute(f"INSERT INTO users (name) VALUES ('{name}')")


# ============================================================
# Part 2: Method Injection
# ============================================================

class Formatter(Protocol):
    def format(self, data: dict) -> str: ...


class JsonFormatter:
    def format(self, data: dict) -> str:
        import json
        return json.dumps(data, indent=2)


class TableFormatter:
    def format(self, data: dict) -> str:
        lines = [f"| {k} | {v} |" for k, v in data.items()]
        return "\n".join(lines)


class ReportGenerator:
    """
    Demonstrates method injection.
    Formatter is provided per-method call.
    """
    
    def __init__(self, db: Database):
        self.db = db
    
    def generate(self, formatter: Formatter) -> str:
        """Formatter is injected at method call time"""
        data = self.db.query("SELECT * FROM reports")
        if not data:
            return "No data"
        return formatter.format(data[0])


# ============================================================
# Part 3: Optional Dependencies
# ============================================================

class Cache(Protocol):
    def get(self, key: str) -> Optional[str]: ...
    def set(self, key: str, value: str) -> None: ...


class InMemoryCache:
    def __init__(self):
        self._store: dict[str, str] = {}
    
    def get(self, key: str) -> Optional[str]:
        return self._store.get(key)
    
    def set(self, key: str, value: str) -> None:
        self._store[key] = value


class ProductService:
    """
    Service with optional cache dependency.
    Works with or without cache.
    """
    
    def __init__(self, db: Database, cache: Optional[Cache] = None):
        self.db = db
        self.cache = cache
    
    def get_product(self, product_id: str) -> Optional[dict]:
        # Try cache first if available
        if self.cache:
            cached = self.cache.get(f"product:{product_id}")
            if cached:
                import json
                return json.loads(cached)
        
        # Query database
        results = self.db.query(f"SELECT * FROM products WHERE id = {product_id}")
        if results:
            product = results[0]
            # Cache result if cache available
            if self.cache:
                import json
                self.cache.set(f"product:{product_id}", json.dumps(product))
            return product
        return None


# ============================================================
# Part 4: Factory Pattern with DI
# ============================================================

@dataclass
class Config:
    """Application configuration"""
    log_to_file: bool = False
    log_file: str = "app.log"
    use_cache: bool = True


class ServiceFactory:
    """
    Factory that creates services with proper dependencies.
    Centralizes dependency wiring.
    """
    
    def __init__(self, config: Config):
        self.config = config
        self._logger: Optional[Logger] = None
        self._db: Optional[Database] = None
        self._cache: Optional[Cache] = None
    
    def get_logger(self) -> Logger:
        if self._logger is None:
            if self.config.log_to_file:
                self._logger = FileLogger(self.config.log_file)
            else:
                self._logger = ConsoleLogger()
        return self._logger
    
    def get_database(self) -> Database:
        if self._db is None:
            self._db = InMemoryDatabase()
        return self._db
    
    def get_cache(self) -> Optional[Cache]:
        if self._cache is None and self.config.use_cache:
            self._cache = InMemoryCache()
        return self._cache
    
    def create_user_service(self) -> UserService:
        return UserService(
            logger=self.get_logger(),
            db=self.get_database()
        )
    
    def create_product_service(self) -> ProductService:
        return ProductService(
            db=self.get_database(),
            cache=self.get_cache()
        )


# ============================================================
# Demonstration
# ============================================================

def main():
    print("=" * 50)
    print("Dependency Injection with Protocol")
    print("=" * 50)
    
    print("\n1. Constructor Injection:")
    logger = ConsoleLogger()
    db = InMemoryDatabase()
    user_service = UserService(logger, db)
    user_service.create_user("Alice")
    print(f"   Users: {user_service.get_all_users()}")
    
    print("\n2. Method Injection:")
    db.execute("INSERT INTO reports ...")  # Add some data
    report_gen = ReportGenerator(db)
    print("   JSON format:")
    print(f"   {report_gen.generate(JsonFormatter())}")
    print("   Table format:")
    print(f"   {report_gen.generate(TableFormatter())}")
    
    print("\n3. Optional Dependencies:")
    # Without cache
    product_service = ProductService(db)
    product_service.db.execute("INSERT INTO products (id, name) VALUES (1, 'Widget')")
    print(f"   Without cache: {product_service.get_product('1')}")
    
    # With cache
    cache = InMemoryCache()
    product_service_cached = ProductService(db, cache)
    print(f"   With cache: {product_service_cached.get_product('1')}")
    
    print("\n4. Factory Pattern:")
    config = Config(log_to_file=False, use_cache=True)
    factory = ServiceFactory(config)
    
    user_svc = factory.create_user_service()
    product_svc = factory.create_product_service()
    
    user_svc.create_user("Bob")
    print(f"   Created via factory, users: {user_svc.get_all_users()}")


if __name__ == "__main__":
    main()
