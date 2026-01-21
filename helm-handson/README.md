# Helm Hands-on Masterclass

로컬 Kind 클러스터에서 직접 실습하며 배우는 Helm 완전 정복 과정

## 📋 사전 준비

```bash
# 필수 도구 설치 확인
docker --version
kind --version
kubectl version --client
helm version
```

### 도구 설치 (macOS)

```bash
# Docker Desktop 설치 후
brew install kind
brew install kubectl
brew install helm
```

---

## 🎯 학습 로드맵

| 단계 | 주제 | 난이도 | 예상 시간 |
|------|------|--------|----------|
| **01** | Helm 기초 - 첫 번째 Chart 사용하기 | ⭐ | 30분 |
| **02** | Chart 구조 이해 - 직접 만들어보기 | ⭐⭐ | 45분 |
| **03** | Values와 템플릿 - 동적 설정 | ⭐⭐ | 45분 |
| **04** | 템플릿 함수와 파이프라인 | ⭐⭐⭐ | 60분 |
| **05** | 조건문과 반복문 | ⭐⭐⭐ | 45분 |
| **06** | Named Templates과 Helpers | ⭐⭐⭐ | 60분 |
| **07** | Dependencies - Chart 의존성 관리 | ⭐⭐⭐⭐ | 60분 |
| **08** | Hooks - 라이프사이클 관리 | ⭐⭐⭐⭐ | 45분 |
| **09** | 테스트와 디버깅 | ⭐⭐⭐ | 30분 |
| **10** | 실전 프로젝트 - 3-tier 앱 배포 | ⭐⭐⭐⭐⭐ | 90분 |

---

## 🚀 시작하기

### Kind 클러스터 생성

```bash
# 클러스터 생성
kind create cluster --name helm-lab

# 확인
kubectl cluster-info --context kind-helm-lab
```

### 각 단계별 학습

```bash
# 예: 01단계 실습
cd 01-helm-basics
cat README.md  # 실습 가이드 읽기
```

---

## 📁 디렉토리 구조

```
helm-handson/
├── README.md                    # 이 파일
├── 01-helm-basics/              # Helm 기초
├── 02-chart-structure/          # Chart 구조
├── 03-values-and-templates/     # Values와 템플릿
├── 04-template-functions/       # 템플릿 함수
├── 05-control-structures/       # 조건문/반복문
├── 06-named-templates/          # Named Templates
├── 07-dependencies/             # 의존성 관리
├── 08-hooks/                    # Lifecycle Hooks
├── 09-testing-debugging/        # 테스트와 디버깅
└── 10-final-project/            # 실전 프로젝트
```

---

## 💡 학습 팁

1. **순서대로 진행하세요** - 각 단계가 이전 내용을 기반으로 합니다
2. **직접 타이핑하세요** - 복붙보다 직접 입력이 학습에 효과적
3. **실험하세요** - 값을 바꿔보고 결과를 확인하세요
4. **에러를 두려워하지 마세요** - 에러 메시지가 최고의 선생님

---

## 🧹 정리

```bash
# 학습 완료 후 클러스터 삭제
kind delete cluster --name helm-lab
```
