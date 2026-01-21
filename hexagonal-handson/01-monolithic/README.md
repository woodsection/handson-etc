# Step 01: 전통적인 단일 파일 구조

## 목표
- 전통적인 방식의 문제점 체험
- "왜 레이어를 분리해야 하는가?"에 대한 답 찾기

## 시나리오
간단한 할일(Todo) 관리 CLI 앱을 만듭니다.

## 실행

```bash
cd 01-monolithic
python main.py
```

## 코드 살펴보기

`main.py`를 열어보세요. 모든 코드가 한 파일에 있습니다:
- SQLite 연결
- SQL 쿼리
- 비즈니스 로직
- CLI 인터페이스

## 문제점 체험하기

### 실습 1: 테스트 작성 시도

`test_main.py`를 실행해보세요:

```bash
pytest test_main.py -v
```

**문제**: DB 없이 테스트할 수 없습니다. 매번 실제 DB가 필요합니다.

### 실습 2: PostgreSQL로 변경 시도

만약 SQLite 대신 PostgreSQL을 사용해야 한다면?
→ `main.py` 전체를 수정해야 합니다.

### 실습 3: 웹 API 추가 시도

CLI 대신 REST API를 추가하려면?
→ 비즈니스 로직이 CLI와 섞여있어서 재사용 불가

## 다음 단계

이 문제들을 해결하기 위해 02-layered로 이동합니다.

```bash
cd ../02-layered
```
