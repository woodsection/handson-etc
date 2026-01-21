"""엔트리포인트 - 의존성 조립"""

from domain.service import TodoService
from adapters.sqlite_repository import SqliteTodoRepository


def run_cli(service: TodoService):
    """CLI 인터페이스"""
    while True:
        print("\n=== Todo 앱 (Hexagonal) ===")
        print("1. 할일 추가")
        print("2. 할일 목록")
        print("3. 할일 완료")
        print("4. 할일 삭제")
        print("5. 통계 보기")
        print("6. 종료")
        
        choice = input("\n선택: ").strip()
        
        if choice == "1":
            title = input("할일 제목: ")
            try:
                todo = service.create_todo(title)
                print(f"추가됨 (ID: {todo.id})")
            except ValueError as e:
                print(f"오류: {e}")
        
        elif choice == "2":
            todos = service.list_todos()
            if not todos:
                print("할일이 없습니다")
            for todo in todos:
                status = "완료" if todo.completed else "미완료"
                overdue = " [오래됨!]" if todo.is_overdue() else ""
                print(f"[{todo.id}] {todo.title} ({status}){overdue}")
        
        elif choice == "3":
            try:
                todo_id = int(input("완료할 할일 ID: "))
                todo = service.complete_todo(todo_id)
                if todo:
                    print("완료 처리됨")
                else:
                    print("할일을 찾을 수 없음")
            except ValueError:
                print("유효한 숫자를 입력하세요")
        
        elif choice == "4":
            try:
                todo_id = int(input("삭제할 할일 ID: "))
                if service.delete_todo(todo_id):
                    print("삭제됨")
                else:
                    print("할일을 찾을 수 없음")
            except ValueError:
                print("유효한 숫자를 입력하세요")
        
        elif choice == "5":
            stats = service.get_stats()
            print(f"\n총 할일: {stats['total']}")
            print(f"완료: {stats['completed']}")
            print(f"미완료: {stats['pending']}")
            print(f"오래된 미완료: {stats['overdue']}")
            print(f"완료율: {stats['completion_rate']:.1f}%")
        
        elif choice == "6":
            print("종료합니다")
            break
        
        else:
            print("잘못된 선택입니다")


if __name__ == "__main__":
    # 의존성 조립 (Composition Root)
    repository = SqliteTodoRepository("todos.db")
    service = TodoService(repository)
    
    # 실행
    run_cli(service)
