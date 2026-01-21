"""
프레젠테이션 레이어: CLI 인터페이스
"""

from service import TodoService


def run_cli():
    service = TodoService()
    
    while True:
        print("\n=== Todo 앱 (레이어드) ===")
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
                todo_id = service.add_todo(title)
                print(f"추가됨 (ID: {todo_id})")
            except ValueError as e:
                print(f"오류: {e}")
        
        elif choice == "2":
            todos = service.list_todos()
            if not todos:
                print("할일이 없습니다")
            for todo in todos:
                status = "완료" if todo["completed"] else "미완료"
                print(f"[{todo['id']}] {todo['title']} ({status})")
        
        elif choice == "3":
            try:
                todo_id = int(input("완료할 할일 ID: "))
                if service.complete_todo(todo_id):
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
            print(f"완료율: {stats['completion_rate']:.1f}%")
        
        elif choice == "6":
            print("종료합니다")
            break
        
        else:
            print("잘못된 선택입니다")
