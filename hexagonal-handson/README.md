# Hexagonal Architecture 핸즈온

전통적인 코드를 단계별로 Hexagonal Architecture로 리팩토링하며 학습합니다.

## 학습 목표

- 왜 레이어를 분리하는지 체감하기
- Port와 Adapter 개념 이해
- 테스트 가능한 코드 작성
- 의존성 방향 규칙 이해

## 사전 준비

```bash
cd /Users/dan/workspace/handson/hexagonal-handson
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 단계별 학습

| 단계 | 디렉토리 | 설명 |
|------|---------|------|
| 01 | `01-monolithic/` | 전통적인 단일 파일 구조 (문제점 체험) |
| 02 | `02-layered/` | 3-tier 레이어드 아키텍처 |
| 03 | `03-domain-extraction/` | 도메인 레이어 분리 |
| 04 | `04-ports-adapters/` | Port와 Adapter 도입 |
| 05 | `05-testing/` | Mock Repository로 테스트 |
| 06 | `06-multiple-adapters/` | 여러 Adapter 구현 (SQLite, JSON) |

각 단계별로 README.md를 따라하세요.

## 실행 방법

```bash
# 각 단계 디렉토리로 이동 후
cd 01-monolithic
python main.py
```
