# 08. Hooks - 라이프사이클 관리

## 🎯 학습 목표

- Helm Hook의 개념과 용도를 이해한다
- 다양한 Hook 타입을 사용한다
- Hook의 실행 순서를 제어한다
- 실전 Hook 사용 사례를 익힌다

---

## 📖 Helm Hook이란?

**릴리스 라이프사이클의 특정 시점에 실행되는 작업**

```
helm install 실행
    ↓
pre-install Hook 실행
    ↓
리소스 생성
    ↓
post-install Hook 실행
    ↓
완료
```

---

## 📖 Hook 타입

| Hook | 실행 시점 |
|------|-----------|
| `pre-install` | install 전, 템플릿 렌더링 후 |
| `post-install` | 모든 리소스 설치 후 |
| `pre-delete` | delete 요청 시, 리소스 삭제 전 |
| `post-delete` | 모든 리소스 삭제 후 |
| `pre-upgrade` | upgrade 전, 템플릿 렌더링 후 |
| `post-upgrade` | 모든 리소스 업그레이드 후 |
| `pre-rollback` | rollback 전 |
| `post-rollback` | rollback 후 |
| `test` | helm test 실행 시 |

---

## 🔨 실습 준비

```bash
cd 08-hooks

mkdir -p hooklab/templates

cat > hooklab/Chart.yaml << 'EOF'
apiVersion: v2
name: hooklab
description: Helm hooks lab
version: 0.1.0
appVersion: "1.0.0"
EOF

cat > hooklab/values.yaml << 'EOF'
app:
  name: hooklab-app

database:
  host: localhost
  name: mydb
  user: admin

migrations:
  enabled: true
EOF
```

---

## 🔨 실습 1: 기본 Hook 생성

### 1-1. Pre-install Hook (DB 마이그레이션 예시)

```bash
cat > hooklab/templates/pre-install-job.yaml << 'EOF'
apiVersion: batch/v1
kind: Job
metadata:
  name: {{ .Release.Name }}-pre-install
  labels:
    app: {{ .Values.app.name }}
  annotations:
    # Hook 지정
    "helm.sh/hook": pre-install
    # Hook 삭제 정책
    "helm.sh/hook-delete-policy": before-hook-creation,hook-succeeded
    # 실행 순서 (낮을수록 먼저)
    "helm.sh/hook-weight": "0"
spec:
  template:
    metadata:
      labels:
        app: {{ .Values.app.name }}-pre-install
    spec:
      restartPolicy: Never
      containers:
        - name: pre-install
          image: busybox
          command:
            - sh
            - -c
            - |
              echo "🚀 Pre-install hook starting..."
              echo "Preparing environment..."
              sleep 2
              echo "Running database migrations..."
              sleep 2
              echo "✅ Pre-install hook completed!"
EOF
```

### 1-2. Post-install Hook (알림 전송 예시)

```bash
cat > hooklab/templates/post-install-job.yaml << 'EOF'
apiVersion: batch/v1
kind: Job
metadata:
  name: {{ .Release.Name }}-post-install
  annotations:
    "helm.sh/hook": post-install
    "helm.sh/hook-delete-policy": before-hook-creation,hook-succeeded
    "helm.sh/hook-weight": "0"
spec:
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: post-install
          image: busybox
          command:
            - sh
            - -c
            - |
              echo "📬 Post-install hook starting..."
              echo "Sending deployment notification..."
              sleep 2
              echo "Verifying application health..."
              sleep 1
              echo "✅ Post-install hook completed!"
EOF
```

### 1-3. 메인 애플리케이션

```bash
cat > hooklab/templates/deployment.yaml << 'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}-app
spec:
  replicas: 1
  selector:
    matchLabels:
      app: {{ .Values.app.name }}
  template:
    metadata:
      labels:
        app: {{ .Values.app.name }}
    spec:
      containers:
        - name: app
          image: nginx:alpine
          ports:
            - containerPort: 80
EOF
```

---

## 🔨 실습 2: Hook 실행 확인

### 2-1. 네임스페이스 생성 및 설치

```bash
kubectl create namespace lab08

helm install hookdemo hooklab --namespace lab08
```

### 2-2. Hook Job 확인

```bash
# Job 목록 (Hook은 완료 후 삭제될 수 있음)
kubectl get jobs -n lab08

# 모든 Pod 확인 (Hook Pod 포함)
kubectl get pods -n lab08

# Hook Job 로그 확인 (완료 전에 실행해야 볼 수 있음)
kubectl logs job/hookdemo-pre-install -n lab08 2>/dev/null || echo "Job already deleted"
kubectl logs job/hookdemo-post-install -n lab08 2>/dev/null || echo "Job already deleted"
```

---

## 🔨 실습 3: Hook 삭제 정책

### 3-1. hook-delete-policy 옵션

| 정책 | 설명 |
|------|------|
| `before-hook-creation` | 새 Hook 생성 전에 이전 Hook 삭제 |
| `hook-succeeded` | Hook 성공 시 삭제 |
| `hook-failed` | Hook 실패 시 삭제 |

```bash
cat > hooklab/templates/keep-hook-job.yaml << 'EOF'
apiVersion: batch/v1
kind: Job
metadata:
  name: {{ .Release.Name }}-keep-hook
  annotations:
    "helm.sh/hook": post-install
    # 삭제하지 않음 - 디버깅용
    "helm.sh/hook-delete-policy": before-hook-creation
spec:
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: keep-hook
          image: busybox
          command: ["sh", "-c", "echo 'This hook remains for debugging'; sleep 1"]
EOF
```

```bash
helm upgrade hookdemo hooklab --namespace lab08

# Job이 남아있음 확인
kubectl get jobs -n lab08
```

---

## 🔨 실습 4: Hook Weight (실행 순서)

### 4-1. 여러 Hook의 순서 제어

```bash
cat > hooklab/templates/ordered-hooks.yaml << 'EOF'
# Weight -5: 가장 먼저 실행
apiVersion: batch/v1
kind: Job
metadata:
  name: {{ .Release.Name }}-hook-first
  annotations:
    "helm.sh/hook": pre-install,pre-upgrade
    "helm.sh/hook-weight": "-5"
    "helm.sh/hook-delete-policy": before-hook-creation,hook-succeeded
spec:
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: first
          image: busybox
          command: ["sh", "-c", "echo '1️⃣ First hook (weight -5)'; sleep 2"]
---
# Weight 0: 두 번째
apiVersion: batch/v1
kind: Job
metadata:
  name: {{ .Release.Name }}-hook-second
  annotations:
    "helm.sh/hook": pre-install,pre-upgrade
    "helm.sh/hook-weight": "0"
    "helm.sh/hook-delete-policy": before-hook-creation,hook-succeeded
spec:
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: second
          image: busybox
          command: ["sh", "-c", "echo '2️⃣ Second hook (weight 0)'; sleep 2"]
---
# Weight 5: 마지막
apiVersion: batch/v1
kind: Job
metadata:
  name: {{ .Release.Name }}-hook-third
  annotations:
    "helm.sh/hook": pre-install,pre-upgrade
    "helm.sh/hook-weight": "5"
    "helm.sh/hook-delete-policy": before-hook-creation,hook-succeeded
spec:
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: third
          image: busybox
          command: ["sh", "-c", "echo '3️⃣ Third hook (weight 5)'; sleep 2"]
EOF
```

```bash
# 기존 release 삭제 후 재설치 (pre-install 확인용)
helm uninstall hookdemo -n lab08
helm install hookdemo hooklab --namespace lab08

# Pod 이벤트로 순서 확인
kubectl get events -n lab08 --sort-by='.lastTimestamp' | grep -E "(hook-first|hook-second|hook-third)"
```

---

## 🔨 실습 5: Upgrade/Delete Hooks

### 5-1. Pre/Post Upgrade Hook

```bash
cat > hooklab/templates/upgrade-hooks.yaml << 'EOF'
apiVersion: batch/v1
kind: Job
metadata:
  name: {{ .Release.Name }}-pre-upgrade-{{ now | date "20060102150405" }}
  annotations:
    "helm.sh/hook": pre-upgrade
    "helm.sh/hook-delete-policy": before-hook-creation,hook-succeeded
spec:
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: pre-upgrade
          image: busybox
          command:
            - sh
            - -c
            - |
              echo "⬆️ Pre-upgrade hook"
              echo "Creating database backup..."
              sleep 2
              echo "Backup complete!"
---
apiVersion: batch/v1
kind: Job
metadata:
  name: {{ .Release.Name }}-post-upgrade-{{ now | date "20060102150405" }}
  annotations:
    "helm.sh/hook": post-upgrade
    "helm.sh/hook-delete-policy": before-hook-creation,hook-succeeded
spec:
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: post-upgrade
          image: busybox
          command:
            - sh
            - -c
            - |
              echo "⬆️ Post-upgrade hook"
              echo "Running smoke tests..."
              sleep 2
              echo "All tests passed!"
EOF
```

```bash
# Upgrade 실행
helm upgrade hookdemo hooklab --namespace lab08 --set app.name=upgraded-app

# Hook 확인
kubectl get jobs -n lab08
```

### 5-2. Pre/Post Delete Hook

```bash
cat > hooklab/templates/delete-hooks.yaml << 'EOF'
apiVersion: batch/v1
kind: Job
metadata:
  name: {{ .Release.Name }}-pre-delete
  annotations:
    "helm.sh/hook": pre-delete
    "helm.sh/hook-delete-policy": hook-succeeded
spec:
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: pre-delete
          image: busybox
          command:
            - sh
            - -c
            - |
              echo "🗑️ Pre-delete hook"
              echo "Creating final backup..."
              sleep 2
              echo "Notifying dependent services..."
              sleep 1
              echo "Pre-delete complete!"
---
apiVersion: batch/v1
kind: Job
metadata:
  name: {{ .Release.Name }}-post-delete
  annotations:
    "helm.sh/hook": post-delete
    "helm.sh/hook-delete-policy": hook-succeeded
spec:
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: post-delete
          image: busybox
          command:
            - sh
            - -c
            - |
              echo "🗑️ Post-delete hook"
              echo "Cleaning up external resources..."
              sleep 2
              echo "Sending deletion notification..."
              sleep 1
              echo "Post-delete complete!"
EOF
```

---

## 🔨 실습 6: Test Hook

### 6-1. Test Hook 생성

```bash
cat > hooklab/templates/tests/test-connection.yaml << 'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: {{ .Release.Name }}-test-connection
  annotations:
    "helm.sh/hook": test
    "helm.sh/hook-delete-policy": before-hook-creation
spec:
  restartPolicy: Never
  containers:
    - name: wget
      image: busybox
      command:
        - sh
        - -c
        - |
          echo "🧪 Testing application connectivity..."
          # 내부 서비스 연결 테스트
          wget -q --spider {{ .Release.Name }}-app:80 && \
            echo "✅ Connection test passed!" || \
            (echo "❌ Connection test failed!" && exit 1)
EOF

mkdir -p hooklab/templates/tests
mv hooklab/templates/tests/test-connection.yaml hooklab/templates/tests/ 2>/dev/null || true
```

### 6-2. Service 추가

```bash
cat > hooklab/templates/service.yaml << 'EOF'
apiVersion: v1
kind: Service
metadata:
  name: {{ .Release.Name }}-app
spec:
  selector:
    app: {{ .Values.app.name }}
  ports:
    - port: 80
      targetPort: 80
EOF
```

### 6-3. 테스트 실행

```bash
helm upgrade hookdemo hooklab --namespace lab08

# 테스트 실행
helm test hookdemo --namespace lab08

# 테스트 Pod 로그
kubectl logs hookdemo-test-connection -n lab08
```

---

## 🔨 실습 7: 실전 예제 - DB 마이그레이션

### 7-1. 실제 마이그레이션 패턴

```bash
cat > hooklab/templates/migration-job.yaml << 'EOF'
{{- if .Values.migrations.enabled }}
apiVersion: batch/v1
kind: Job
metadata:
  name: {{ .Release.Name }}-migration
  annotations:
    "helm.sh/hook": pre-install,pre-upgrade
    "helm.sh/hook-weight": "-1"
    "helm.sh/hook-delete-policy": before-hook-creation
spec:
  backoffLimit: 3
  activeDeadlineSeconds: 300
  template:
    metadata:
      labels:
        app: {{ .Values.app.name }}-migration
    spec:
      restartPolicy: OnFailure
      containers:
        - name: migration
          image: busybox
          env:
            - name: DB_HOST
              value: {{ .Values.database.host | quote }}
            - name: DB_NAME
              value: {{ .Values.database.name | quote }}
            - name: DB_USER
              value: {{ .Values.database.user | quote }}
          command:
            - sh
            - -c
            - |
              echo "🔄 Starting database migration..."
              echo "Database: $DB_HOST/$DB_NAME"
              echo "User: $DB_USER"
              
              # 실제로는 여기서 마이그레이션 도구 실행
              # flyway migrate 또는 alembic upgrade head
              
              echo "Checking database connection..."
              sleep 2
              echo "Applying migrations..."
              sleep 3
              echo "Verifying schema..."
              sleep 1
              echo "✅ Migration completed successfully!"
{{- end }}
EOF
```

```bash
helm upgrade hookdemo hooklab --namespace lab08

# Migration Job 확인
kubectl get jobs -n lab08
kubectl logs -l app=hooklab-app-migration -n lab08
```

---

## 📖 Hook 사용 시 주의사항

### 1. Hook 리소스는 Release에 포함되지 않음

```bash
# Hook으로 생성된 리소스는 helm list에서 관리되지 않음
helm get manifest hookdemo -n lab08 | grep -A5 "kind: Job"
# Hook Job은 여기 안 나옴
```

### 2. Hook 실패 시 동작

- Hook 실패 → Release 설치/업그레이드 실패
- `--atomic` 플래그: 실패 시 자동 롤백
- `--wait` 플래그: 리소스 Ready까지 대기

```bash
helm upgrade hookdemo hooklab --namespace lab08 --wait --timeout 5m
```

### 3. CRD는 crd-install Hook 대신 crds/ 디렉토리 사용

```
mychart/
├── crds/
│   └── myresource.yaml   # CRD 정의
└── templates/
    └── myresource-instance.yaml
```

---

## ✅ 체크리스트

- [ ] Hook 어노테이션을 이해했다
- [ ] pre-install, post-install Hook을 만들 수 있다
- [ ] hook-weight로 실행 순서를 제어할 수 있다
- [ ] hook-delete-policy를 적절히 설정할 수 있다
- [ ] test Hook을 만들고 실행할 수 있다

---

## 🧹 정리

```bash
helm uninstall hookdemo -n lab08
kubectl delete namespace lab08
rm -rf hooklab
```

---

## ➡️ 다음 단계

[09. 테스트와 디버깅](../09-testing-debugging/README.md)
