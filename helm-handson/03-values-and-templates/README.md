# 03. Values와 템플릿 - 동적 설정

## 🎯 학습 목표

- Values의 구조화 방법을 익힌다
- 템플릿 문법 `{{ }}` 을 이해한다
- Values 우선순위를 파악한다
- 다양한 데이터 타입을 다룬다

---

## 📖 Values란?

**Values = Chart의 설정값**

- `values.yaml`: 기본값 정의
- `-f custom.yaml`: 파일로 오버라이드
- `--set key=value`: CLI로 오버라이드

---

## 🔨 실습 준비

```bash
cd 03-values-and-templates

# Chart 생성
mkdir -p webapp/templates
```

---

## 🔨 실습 1: 구조화된 Values 설계

### 1-1. Chart.yaml

```bash
cat > webapp/Chart.yaml << 'EOF'
apiVersion: v2
name: webapp
description: Web application chart for learning values
version: 0.1.0
appVersion: "1.0.0"
EOF
```

### 1-2. values.yaml (잘 구조화된 예시)

```bash
cat > webapp/values.yaml << 'EOF'
# ===================
# 이미지 설정
# ===================
image:
  repository: nginx
  tag: "1.24"
  pullPolicy: IfNotPresent

# ===================
# 배포 설정
# ===================
replicaCount: 1

# ===================
# 서비스 설정
# ===================
service:
  enabled: true
  type: ClusterIP
  port: 80

# ===================
# 리소스 설정
# ===================
resources:
  requests:
    cpu: 100m
    memory: 128Mi
  limits:
    cpu: 200m
    memory: 256Mi

# ===================
# 환경 변수
# ===================
env:
  - name: APP_ENV
    value: "development"
  - name: LOG_LEVEL
    value: "info"

# ===================
# 레이블과 어노테이션
# ===================
labels:
  team: platform
  tier: frontend

annotations: {}

# ===================
# ConfigMap 데이터
# ===================
config:
  app.conf: |
    server {
      listen 80;
      server_name localhost;
    }
  settings.json: |
    {
      "debug": true,
      "timeout": 30
    }
EOF
```

---

## 🔨 실습 2: 템플릿에서 Values 사용

### 2-1. Deployment 템플릿

```bash
cat > webapp/templates/deployment.yaml << 'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}-webapp
  labels:
    app: {{ .Release.Name }}-webapp
    {{- range $key, $value := .Values.labels }}
    {{ $key }}: {{ $value | quote }}
    {{- end }}
  {{- with .Values.annotations }}
  annotations:
    {{- toYaml . | nindent 4 }}
  {{- end }}
spec:
  replicas: {{ .Values.replicaCount }}
  selector:
    matchLabels:
      app: {{ .Release.Name }}-webapp
  template:
    metadata:
      labels:
        app: {{ .Release.Name }}-webapp
    spec:
      containers:
        - name: webapp
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
          imagePullPolicy: {{ .Values.image.pullPolicy }}
          ports:
            - containerPort: 80
          {{- if .Values.env }}
          env:
            {{- toYaml .Values.env | nindent 12 }}
          {{- end }}
          resources:
            {{- toYaml .Values.resources | nindent 12 }}
          {{- if .Values.config }}
          volumeMounts:
            - name: config-volume
              mountPath: /etc/config
          {{- end }}
      {{- if .Values.config }}
      volumes:
        - name: config-volume
          configMap:
            name: {{ .Release.Name }}-config
      {{- end }}
EOF
```

### 2-2. Service 템플릿

```bash
cat > webapp/templates/service.yaml << 'EOF'
{{- if .Values.service.enabled }}
apiVersion: v1
kind: Service
metadata:
  name: {{ .Release.Name }}-webapp
spec:
  type: {{ .Values.service.type }}
  selector:
    app: {{ .Release.Name }}-webapp
  ports:
    - port: {{ .Values.service.port }}
      targetPort: 80
{{- end }}
EOF
```

### 2-3. ConfigMap 템플릿

```bash
cat > webapp/templates/configmap.yaml << 'EOF'
{{- if .Values.config }}
apiVersion: v1
kind: ConfigMap
metadata:
  name: {{ .Release.Name }}-config
data:
  {{- range $filename, $content := .Values.config }}
  {{ $filename }}: |
    {{- $content | nindent 4 }}
  {{- end }}
{{- end }}
EOF
```

---

## 🔨 실습 3: 템플릿 렌더링 확인

### 3-1. 기본값으로 렌더링

```bash
helm template my-app webapp
```

### 3-2. 특정 파일만 확인

```bash
# Deployment만
helm template my-app webapp -s templates/deployment.yaml

# ConfigMap만
helm template my-app webapp -s templates/configmap.yaml
```

---

## 🔨 실습 4: Values 오버라이드

### 4-1. 파일로 오버라이드

```bash
cat > production.yaml << 'EOF'
replicaCount: 3

image:
  tag: "1.25"

resources:
  requests:
    cpu: 500m
    memory: 512Mi
  limits:
    cpu: 1000m
    memory: 1Gi

env:
  - name: APP_ENV
    value: "production"
  - name: LOG_LEVEL
    value: "warn"

labels:
  team: platform
  tier: frontend
  env: production
EOF
```

```bash
helm template my-app webapp -f production.yaml
```

### 4-2. --set으로 오버라이드

```bash
# 단순 값
helm template my-app webapp --set replicaCount=5

# 중첩된 값
helm template my-app webapp --set image.tag=1.26

# 여러 값
helm template my-app webapp \
  --set replicaCount=5 \
  --set image.tag=1.26 \
  --set service.type=NodePort
```

### 4-3. 복잡한 값 (--set-string, --set-json)

```bash
# 문자열 강제 (숫자처럼 보이는 문자열)
helm template my-app webapp --set-string image.tag=1.0

# JSON으로 복잡한 값
helm template my-app webapp --set-json 'labels={"env":"staging","version":"v2"}'
```

---

## 🔨 실습 5: Values 우선순위

**우선순위 (낮음 → 높음):**

1. `values.yaml` (Chart 기본값)
2. 부모 Chart의 values (subchart인 경우)
3. `-f` 파일들 (순서대로 적용)
4. `--set` 값들

### 5-1. 우선순위 실험

```bash
# staging.yaml
cat > staging.yaml << 'EOF'
replicaCount: 2
image:
  tag: "staging"
EOF

# 우선순위 확인
# values.yaml: replicaCount=1, tag=1.24
# staging.yaml: replicaCount=2, tag=staging
# --set: replicaCount=10

helm template my-app webapp -f staging.yaml --set replicaCount=10 | grep -A5 "replicas:"
# 결과: replicas: 10 (--set이 최종 승리)
```

---

## 🔨 실습 6: 데이터 타입 다루기

### 6-1. 다양한 타입 예시

```bash
cat > webapp/templates/types-demo.yaml << 'EOF'
# 이 파일은 데이터 타입 학습용 (실제 배포 X)
{{- /*
YAML 데이터 타입 예시:
*/ -}}

---
# String
string_example: {{ .Values.image.repository }}
string_quoted: {{ .Values.image.repository | quote }}

# Number
number_example: {{ .Values.replicaCount }}

# Boolean (values.yaml에 enabled: true 추가 후)
bool_example: {{ .Values.service.enabled }}

# List (env 배열)
list_example:
{{- range .Values.env }}
  - {{ .name }}: {{ .value }}
{{- end }}

# Map (labels)
map_example:
{{- range $key, $value := .Values.labels }}
  {{ $key }}: {{ $value }}
{{- end }}

# Multiline String (config)
multiline_example: |
{{- range $filename, $content := .Values.config }}
  --- {{ $filename }} ---
  {{ $content | indent 2 }}
{{- end }}
EOF
```

```bash
helm template my-app webapp -s templates/types-demo.yaml
```

### 6-2. 정리

```bash
rm webapp/templates/types-demo.yaml
```

---

## 🔨 실습 7: 실제 배포

```bash
# 네임스페이스 생성
kubectl create namespace lab03

# 배포
helm install my-webapp webapp -n lab03

# 확인
kubectl get all -n lab03
kubectl get configmap -n lab03
kubectl describe configmap my-webapp-config -n lab03
```

---

## 📖 자주 사용하는 템플릿 패턴

### 값이 있을 때만 출력

```yaml
{{- if .Values.annotations }}
annotations:
  {{- toYaml .Values.annotations | nindent 4 }}
{{- end }}
```

### 기본값 설정

```yaml
replicas: {{ .Values.replicaCount | default 1 }}
```

### 인용 부호 추가

```yaml
value: {{ .Values.someValue | quote }}
```

### 들여쓰기 조절

```yaml
resources:
  {{- toYaml .Values.resources | nindent 2 }}
```

---

## ✅ 체크리스트

- [ ] values.yaml을 구조적으로 설계할 수 있다
- [ ] 템플릿에서 `.Values.xxx`로 값을 참조할 수 있다
- [ ] `-f`와 `--set`으로 값을 오버라이드할 수 있다
- [ ] Values 우선순위를 이해했다
- [ ] 다양한 데이터 타입(string, number, list, map)을 다룰 수 있다

---

## 🧹 정리

```bash
helm uninstall my-webapp -n lab03 2>/dev/null
kubectl delete namespace lab03
rm -f production.yaml staging.yaml
```

---

## ➡️ 다음 단계

[04. 템플릿 함수와 파이프라인](../04-template-functions/README.md)
