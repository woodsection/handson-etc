# 07. Dependencies - Chart 의존성 관리

## 🎯 학습 목표

- Chart 의존성(subchart) 개념을 이해한다
- `Chart.yaml`에서 의존성을 정의한다
- 의존 Chart의 values를 오버라이드한다
- 조건부 의존성을 설정한다

---

## 📖 의존성이란?

**예시: 웹 애플리케이션**

```
my-webapp (부모 Chart)
├── backend (직접 정의)
└── dependencies:
    ├── postgresql (Bitnami Chart)
    ├── redis (Bitnami Chart)
    └── elasticsearch (Elastic Chart)
```

직접 만들지 않고, 검증된 Chart를 재사용!

---

## 🔨 실습 준비

```bash
cd 07-dependencies

mkdir -p parent-chart/templates
```

---

## 🔨 실습 1: 기본 의존성 설정

### 1-1. 부모 Chart 생성

```bash
cat > parent-chart/Chart.yaml << 'EOF'
apiVersion: v2
name: parent-chart
description: Parent chart with dependencies
version: 0.1.0
appVersion: "1.0.0"

# 의존성 정의
dependencies:
  # Bitnami Redis
  - name: redis
    version: "18.x.x"  # 18.x.x 중 최신
    repository: https://charts.bitnami.com/bitnami
EOF

cat > parent-chart/values.yaml << 'EOF'
# 부모 Chart 설정
app:
  name: myapp

# Redis 의존성 설정 오버라이드
redis:
  auth:
    enabled: false
  architecture: standalone
  master:
    persistence:
      enabled: false
EOF
```

### 1-2. 의존성 다운로드

```bash
cd parent-chart

# 의존성 업데이트 (charts/ 디렉토리에 다운로드)
helm dependency update

# 확인
ls charts/

# 의존성 목록
helm dependency list

cd ..
```

---

## 🔨 실습 2: 부모 Chart 템플릿 작성

### 2-1. ConfigMap 생성

```bash
cat > parent-chart/templates/configmap.yaml << 'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: {{ .Release.Name }}-config
data:
  app_name: {{ .Values.app.name | quote }}
  # 의존 Chart의 서비스 이름 참조
  redis_host: "{{ .Release.Name }}-redis-master"
  redis_port: "6379"
EOF
```

### 2-2. 간단한 Deployment

```bash
cat > parent-chart/templates/deployment.yaml << 'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}-app
spec:
  replicas: 1
  selector:
    matchLabels:
      app: {{ .Release.Name }}-app
  template:
    metadata:
      labels:
        app: {{ .Release.Name }}-app
    spec:
      containers:
        - name: app
          image: busybox
          command: ["sh", "-c", "while true; do echo connected to redis at $REDIS_HOST; sleep 30; done"]
          env:
            - name: REDIS_HOST
              valueFrom:
                configMapKeyRef:
                  name: {{ .Release.Name }}-config
                  key: redis_host
EOF
```

---

## 🔨 실습 3: 배포 및 확인

### 3-1. 네임스페이스 생성 및 배포

```bash
kubectl create namespace lab07

helm install myapp parent-chart --namespace lab07
```

### 3-2. 확인

```bash
# 모든 리소스 확인
kubectl get all -n lab07

# ConfigMap 확인
kubectl get configmap -n lab07
kubectl describe configmap myapp-config -n lab07

# 로그 확인
kubectl logs -l app=myapp-app -n lab07
```

---

## 🔨 실습 4: 의존성 Values 오버라이드

### 4-1. values.yaml에서 오버라이드

```bash
cat > parent-chart/values.yaml << 'EOF'
app:
  name: myapp

# Redis 설정 오버라이드
# 키 이름 = 의존성 이름 (redis)
redis:
  auth:
    enabled: false
  architecture: standalone
  master:
    persistence:
      enabled: false
    resources:
      requests:
        cpu: 50m
        memory: 64Mi
      limits:
        cpu: 100m
        memory: 128Mi
EOF
```

### 4-2. 업그레이드

```bash
helm upgrade myapp parent-chart --namespace lab07

# Redis Pod 리소스 확인
kubectl get pod -l app.kubernetes.io/name=redis -n lab07 -o yaml | grep -A10 resources
```

### 4-3. CLI로 오버라이드

```bash
# --set으로 의존성 값 변경
helm upgrade myapp parent-chart \
  --namespace lab07 \
  --set redis.architecture=replication \
  --set redis.replica.replicaCount=2
```

---

## 🔨 실습 5: 조건부 의존성

### 5-1. condition 사용

```bash
cat > parent-chart/Chart.yaml << 'EOF'
apiVersion: v2
name: parent-chart
description: Parent chart with conditional dependencies
version: 0.1.0
appVersion: "1.0.0"

dependencies:
  - name: redis
    version: "18.x.x"
    repository: https://charts.bitnami.com/bitnami
    # condition: values에서 이 경로가 true일 때만 활성화
    condition: redis.enabled
    
  - name: postgresql
    version: "13.x.x"
    repository: https://charts.bitnami.com/bitnami
    condition: postgresql.enabled
EOF
```

### 5-2. Values에서 활성화/비활성화

```bash
cat > parent-chart/values.yaml << 'EOF'
app:
  name: myapp

# Redis 활성화
redis:
  enabled: true
  auth:
    enabled: false
  architecture: standalone
  master:
    persistence:
      enabled: false

# PostgreSQL 비활성화
postgresql:
  enabled: false
  auth:
    postgresPassword: "secret123"
EOF
```

### 5-3. 의존성 업데이트 및 배포

```bash
cd parent-chart
helm dependency update
cd ..

helm upgrade myapp parent-chart --namespace lab07

# Redis만 배포됨
kubectl get pods -n lab07
```

### 5-4. PostgreSQL 활성화

```bash
helm upgrade myapp parent-chart \
  --namespace lab07 \
  --set postgresql.enabled=true \
  --set postgresql.auth.postgresPassword=secret123

# PostgreSQL도 배포됨
kubectl get pods -n lab07
```

---

## 🔨 실습 6: tags를 이용한 그룹 제어

### 6-1. tags 설정

```bash
cat > parent-chart/Chart.yaml << 'EOF'
apiVersion: v2
name: parent-chart
description: Parent chart with tags
version: 0.1.0
appVersion: "1.0.0"

dependencies:
  - name: redis
    version: "18.x.x"
    repository: https://charts.bitnami.com/bitnami
    condition: redis.enabled
    tags:
      - database
      - cache
    
  - name: postgresql
    version: "13.x.x"
    repository: https://charts.bitnami.com/bitnami
    condition: postgresql.enabled
    tags:
      - database
EOF
```

### 6-2. tags로 그룹 제어

```bash
cat > parent-chart/values.yaml << 'EOF'
app:
  name: myapp

# 태그로 그룹 제어
tags:
  database: true    # redis, postgresql 모두 활성화
  cache: false      # cache 태그 비활성화 (redis는 database 태그가 true라 활성화됨)

# 개별 condition이 tags보다 우선
redis:
  enabled: true
  auth:
    enabled: false
  architecture: standalone
  master:
    persistence:
      enabled: false

postgresql:
  enabled: true
  auth:
    postgresPassword: "secret123"
  primary:
    persistence:
      enabled: false
EOF
```

```bash
cd parent-chart && helm dependency update && cd ..
helm upgrade myapp parent-chart --namespace lab07
```

---

## 🔨 실습 7: 로컬 Chart 의존성

### 7-1. 로컬 subchart 생성

```bash
mkdir -p parent-chart/charts/local-subchart/templates

cat > parent-chart/charts/local-subchart/Chart.yaml << 'EOF'
apiVersion: v2
name: local-subchart
description: A local subchart
version: 0.1.0
EOF

cat > parent-chart/charts/local-subchart/values.yaml << 'EOF'
message: "Hello from local subchart"
EOF

cat > parent-chart/charts/local-subchart/templates/configmap.yaml << 'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: {{ .Release.Name }}-local-subchart
data:
  message: {{ .Values.message | quote }}
EOF
```

### 7-2. 로컬 의존성 참조

```bash
cat > parent-chart/Chart.yaml << 'EOF'
apiVersion: v2
name: parent-chart
description: Parent chart with local dependency
version: 0.1.0
appVersion: "1.0.0"

dependencies:
  # 원격 Chart
  - name: redis
    version: "18.x.x"
    repository: https://charts.bitnami.com/bitnami
    condition: redis.enabled
    
  # 로컬 Chart (file:// 프로토콜)
  - name: local-subchart
    version: "0.1.0"
    repository: "file://charts/local-subchart"
EOF
```

### 7-3. 로컬 subchart 값 오버라이드

```bash
cat > parent-chart/values.yaml << 'EOF'
app:
  name: myapp

redis:
  enabled: true
  auth:
    enabled: false
  architecture: standalone
  master:
    persistence:
      enabled: false

# 로컬 subchart 값 오버라이드
local-subchart:
  message: "Customized message from parent!"
EOF
```

```bash
cd parent-chart && helm dependency update && cd ..
helm upgrade myapp parent-chart --namespace lab07

# 확인
kubectl get configmap myapp-local-subchart -n lab07 -o yaml
```

---

## 🔨 실습 8: 의존성에서 값 가져오기

### 8-1. import-values 사용

```bash
cat > parent-chart/Chart.yaml << 'EOF'
apiVersion: v2
name: parent-chart
description: Parent chart with import-values
version: 0.1.0
appVersion: "1.0.0"

dependencies:
  - name: redis
    version: "18.x.x"
    repository: https://charts.bitnami.com/bitnami
    condition: redis.enabled
    # subchart의 exports를 부모로 가져오기
    import-values:
      - child: master.service
        parent: redisService
        
  - name: local-subchart
    version: "0.1.0"
    repository: "file://charts/local-subchart"
EOF
```

---

## 📖 의존성 관리 명령어

| 명령어 | 설명 |
|--------|------|
| `helm dependency list` | 의존성 목록 확인 |
| `helm dependency update` | 의존성 다운로드/업데이트 |
| `helm dependency build` | Chart.lock 기반으로 빌드 |

---

## 📖 의존성 우선순위

1. `condition`: 개별 조건 (최우선)
2. `tags`: 그룹 조건
3. 기본값: 활성화됨

```yaml
# condition이 tags보다 우선
dependencies:
  - name: redis
    condition: redis.enabled    # 이게 false면 tags와 무관하게 비활성화
    tags:
      - database
```

---

## ✅ 체크리스트

- [ ] `Chart.yaml`에 dependencies를 정의할 수 있다
- [ ] `helm dependency update`로 의존성을 다운로드할 수 있다
- [ ] values에서 의존 Chart 값을 오버라이드할 수 있다
- [ ] `condition`으로 조건부 의존성을 설정할 수 있다
- [ ] 로컬 Chart를 의존성으로 추가할 수 있다

---

## 🧹 정리

```bash
helm uninstall myapp -n lab07
kubectl delete namespace lab07
rm -rf parent-chart
```

---

## ➡️ 다음 단계

[08. Hooks - 라이프사이클 관리](../08-hooks/README.md)
