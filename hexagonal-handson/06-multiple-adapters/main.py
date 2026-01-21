"""CLI with adapter selection - demonstrates swapping implementations"""

import argparse
import sys
from domain import TodoService, TodoRepository
from adapters import SQLiteTodoRepository, InMemoryTodoRepository, JsonTodoRepository


def get_repository(adapter_type: str) -> TodoRepository:
    """Factory function to create the right adapter"""
    if adapter_type == "sqlite":
        return SQLiteTodoRepository("todos.db")
    elif adapter_type == "json":
        return JsonTodoRepository("todos.json")
    elif adapter_type == "memory":
        return InMemoryTodoRepository()
    else:
        raise ValueError(f"Unknown adapter: {adapter_type}")


def main():
    parser = argparse.ArgumentParser(description="Todo CLI with multiple adapters")
    parser.add_argument(
        "--adapter", "-a",
        choices=["sqlite", "json", "memory"],
        default="sqlite",
        help="Storage adapter to use (default: sqlite)"
    )
    parser.add_argument("command", choices=["add", "list", "complete", "delete", "stats"])
    parser.add_argument("args", nargs="*", help="Command arguments")
    
    args = parser.parse_args()
    
    # Create repository and service
    repo = get_repository(args.adapter)
    service = TodoService(repo)
    
    print(f"[Using {args.adapter} adapter]")
    
    if args.command == "add":
        if not args.args:
            print("Usage: main.py add <title>")
            sys.exit(1)
        title = " ".join(args.args)
        try:
            todo = service.create_todo(title)
            print(f"Created: [{todo.id}] {todo}")
        except ValueError as e:
            print(f"Error: {e}")
            sys.exit(1)
    
    elif args.command == "list":
        todos = service.list_todos()
        if not todos:
            print("No todos yet!")
        else:
            for todo in todos:
                print(f"[{todo.id}] {todo}")
    
    elif args.command == "complete":
        if not args.args:
            print("Usage: main.py complete <id>")
            sys.exit(1)
        todo_id = int(args.args[0])
        todo = service.complete_todo(todo_id)
        if todo:
            print(f"Completed: {todo}")
        else:
            print(f"Todo {todo_id} not found")
    
    elif args.command == "delete":
        if not args.args:
            print("Usage: main.py delete <id>")
            sys.exit(1)
        todo_id = int(args.args[0])
        if service.delete_todo(todo_id):
            print(f"Deleted todo {todo_id}")
        else:
            print(f"Todo {todo_id} not found")
    
    elif args.command == "stats":
        stats = service.get_stats()
        print(f"Total: {stats['total']}")
        print(f"Completed: {stats['completed']}")
        print(f"Pending: {stats['pending']}")
        print(f"Overdue: {stats['overdue']}")
        print(f"Completion rate: {stats['completion_rate']:.1f}%")


if __name__ == "__main__":
    main()
