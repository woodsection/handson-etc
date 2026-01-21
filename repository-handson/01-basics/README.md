# Step 01: Repository Basics

## The Pattern

Repository acts as a collection-like interface for domain objects.

```
┌──────────────┐       ┌──────────────┐       ┌──────────────┐
│   Service    │──────▶│  Repository  │──────▶│   Database   │
│  (Business)  │       │  (Interface) │       │  (Storage)   │
└──────────────┘       └──────────────┘       └──────────────┘
```

The Service only knows about Repository interface.
It doesn't know (or care) if data is stored in:
- SQLite
- PostgreSQL
- In-memory dict
- A file
- An API

## Run

```bash
python example.py
python -m pytest test_repository.py -v
```
