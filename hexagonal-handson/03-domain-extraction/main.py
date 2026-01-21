"""
CLI Entry Point

Same interface as Step 02, but now using domain entities.
"""

import sys
from db import init_db
from service import TodoService


def main():
    init_db()
    service = TodoService()
    
    if len(sys.argv) < 2:
        print("Usage: python main.py <command> [args]")
        print("Commands: add, list, complete, delete, stats")
        return
    
    command = sys.argv[1]
    
    if command == "add":
        if len(sys.argv) < 3:
            print("Usage: python main.py add <title>")
            return
        title = " ".join(sys.argv[2:])
        try:
            todo = service.create_todo(title)
            print(f"Created: [{todo.id}] {todo.title}")
        except ValueError as e:
            print(f"Error: {e}")
    
    elif command == "list":
        todos = service.list_todos()
        if not todos:
            print("No todos yet!")
        else:
            for todo in todos:
                # Using Todo's __str__ method
                print(f"[{todo.id}] {todo}")
    
    elif command == "complete":
        if len(sys.argv) < 3:
            print("Usage: python main.py complete <id>")
            return
        todo_id = int(sys.argv[2])
        todo = service.complete_todo(todo_id)
        if todo:
            print(f"Completed: {todo}")
        else:
            print(f"Todo {todo_id} not found")
    
    elif command == "delete":
        if len(sys.argv) < 3:
            print("Usage: python main.py delete <id>")
            return
        todo_id = int(sys.argv[2])
        if service.delete_todo(todo_id):
            print(f"Deleted todo {todo_id}")
        else:
            print(f"Todo {todo_id} not found")
    
    elif command == "stats":
        stats = service.get_stats()
        print(f"Total: {stats['total']}")
        print(f"Completed: {stats['completed']}")
        print(f"Pending: {stats['pending']}")
        print(f"Overdue: {stats['overdue']}")
        print(f"Completion rate: {stats['completion_rate']:.1f}%")
    
    else:
        print(f"Unknown command: {command}")


if __name__ == "__main__":
    main()
