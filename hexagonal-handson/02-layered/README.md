# Step 02: 3-tier 레이어드 아키텍처

## 목표
- 코드를 레이어로 분리
- 관심사 분리의 첫 단계
- 여전히 남아있는 문제점 파악

## 변경 사항

단일 파일을 3개 레이어로 분리:

```
02-layered/
├── db.py          # 데이터 레이어 (DB 연결, SQL)
├── service.py     # 비즈니스 레이어 (로직)
├── cli.py         # 프레젠테이션 레이어 (CLI)
└── main.py        # 엔트리포인트
```

## 실행

```bash
python main.py
```

## 개선된 점

1. 각 레이어가 하나의 책임만 가짐
2. CLI를 웹으로 바꿔도 service.py는 그대로
3. 코드 탐색이 쉬워짐

## 여전히 남은 문제점

### 실습 1: 테스트 해보기

```bash
pytest test_service.py -v
```

여전히 service.py가 db.py에 직접 의존합니다.
→ 실제 DB 없이 테스트 불가능!

### 실습 2: 의존성 방향 확인

```
service.py → db.py (구체 모듈에 의존)
```

고수준 모듈(service)이 저수준 모듈(db)에 의존합니다.
이것이 DIP(의존성 역전 원칙) 위반입니다.

## 다음 단계

도메인을 분리하여 순수한 비즈니스 로직을 만듭니다.

```bash
cd ../03-domain-extraction
```
