# 01. Helm 기초 - 첫 번째 Chart 사용하기

## 🎯 학습 목표

- Helm이 무엇인지 이해한다
- 기본 Helm 명령어를 익힌다
- 공개 Chart를 설치하고 관리한다

---

## 📖 Helm이란?

**Helm = Kubernetes의 패키지 매니저**

- **apt/yum** (Linux) 또는 **brew** (macOS)처럼 Kubernetes 앱을 설치/관리
- **Chart** = Kubernetes 리소스들의 패키지
- **Release** = Chart가 설치된 인스턴스

### 왜 Helm을 사용하나요?

```yaml
# Helm 없이: 여러 YAML 파일을 직접 관리
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
kubectl apply -f configmap.yaml
kubectl apply -f secret.yaml
# ... 수십 개의 파일들

# Helm 사용: 한 줄로 끝
helm install myapp ./my-chart
```

---

## 🔨 실습 1: Helm 기본 명령어

### 1-1. 버전 확인

```bash
helm version
```

### 1-2. 도움말 보기

```bash
helm --help
helm install --help
```

---

## 🔨 실습 2: Repository 관리

Helm Chart들은 Repository에 저장됩니다.

### 2-1. Bitnami Repository 추가

```bash
# 유명한 Chart Repository 추가
helm repo add bitnami https://charts.bitnami.com/bitnami

# 확인
helm repo list
```

### 2-2. Repository 업데이트

```bash
helm repo update
```

### 2-3. Chart 검색

```bash
# nginx 관련 Chart 검색
helm search repo nginx

# 모든 버전 보기
helm search repo bitnami/nginx --versions
```

---

## 🔨 실습 3: Chart 설치하기

### 3-1. nginx 설치

```bash
# 네임스페이스 생성
kubectl create namespace lab01

# nginx Chart 설치
helm install my-nginx bitnami/nginx --namespace lab01
```

**명령어 구조:**
```
helm install [RELEASE-NAME] [CHART] [FLAGS]
          ↓              ↓        ↓
       my-nginx    bitnami/nginx  --namespace lab01
```

### 3-2. 설치 확인

```bash
# Helm Release 목록
helm list -n lab01

# Kubernetes 리소스 확인
kubectl get all -n lab01
```

### 3-3. Release 상세 정보

```bash
# Release 상태
helm status my-nginx -n lab01

# Release에 적용된 values
helm get values my-nginx -n lab01

# Release의 모든 정보
helm get all my-nginx -n lab01
```

---

## 🔨 실습 4: Values로 설정 변경

### 4-1. 기본 Values 확인

```bash
# Chart의 기본 values 보기
helm show values bitnami/nginx | head -100
```

### 4-2. Values 파일로 설정

```bash
# values 파일 생성
cat > custom-values.yaml << 'EOF'
replicaCount: 2

service:
  type: ClusterIP
  port: 8080

resources:
  limits:
    cpu: 200m
    memory: 256Mi
  requests:
    cpu: 100m
    memory: 128Mi
EOF
```

### 4-3. Values 적용하여 업그레이드

```bash
# 설정 변경 적용
helm upgrade my-nginx bitnami/nginx \
  --namespace lab01 \
  -f custom-values.yaml

# 변경사항 확인
kubectl get pods -n lab01
kubectl get svc -n lab01
```

### 4-4. CLI로 Values 전달

```bash
# --set 옵션으로 개별 값 설정
helm upgrade my-nginx bitnami/nginx \
  --namespace lab01 \
  -f custom-values.yaml \
  --set replicaCount=3
```

---

## 🔨 실습 5: Release 히스토리와 롤백

### 5-1. 히스토리 확인

```bash
helm history my-nginx -n lab01
```

### 5-2. 롤백

```bash
# 이전 버전으로 롤백
helm rollback my-nginx 1 -n lab01

# 확인
helm history my-nginx -n lab01
kubectl get pods -n lab01
```

---

## 🔨 실습 6: Release 삭제

### 6-1. 삭제

```bash
helm uninstall my-nginx -n lab01
```

### 6-2. 확인

```bash
helm list -n lab01
kubectl get all -n lab01
```

---

## 🔨 실습 7: Dry-run과 템플릿 렌더링

설치 전에 어떤 리소스가 생성될지 미리 확인할 수 있습니다.

### 7-1. Dry-run

```bash
helm install my-nginx bitnami/nginx \
  --namespace lab01 \
  --dry-run \
  -f custom-values.yaml
```

### 7-2. Template만 출력

```bash
helm template my-nginx bitnami/nginx \
  -f custom-values.yaml
```

---

## 📝 핵심 명령어 정리

| 명령어 | 설명 |
|--------|------|
| `helm repo add` | Repository 추가 |
| `helm repo update` | Repository 정보 갱신 |
| `helm search repo` | Chart 검색 |
| `helm install` | Chart 설치 |
| `helm upgrade` | Release 업그레이드 |
| `helm list` | Release 목록 |
| `helm status` | Release 상태 |
| `helm history` | Release 히스토리 |
| `helm rollback` | 이전 버전으로 롤백 |
| `helm uninstall` | Release 삭제 |
| `helm show values` | Chart 기본 values |
| `helm template` | 템플릿 렌더링 (미리보기) |

---

## ✅ 체크리스트

- [ ] Helm repo를 추가하고 검색할 수 있다
- [ ] Chart를 설치하고 삭제할 수 있다
- [ ] values 파일로 설정을 변경할 수 있다
- [ ] Release를 롤백할 수 있다
- [ ] dry-run으로 미리 확인할 수 있다

---

## 🧹 정리

```bash
# 실습 리소스 정리
helm uninstall my-nginx -n lab01 2>/dev/null
kubectl delete namespace lab01
```

---

## ➡️ 다음 단계

[02. Chart 구조 이해 - 직접 만들어보기](../02-chart-structure/README.md)
