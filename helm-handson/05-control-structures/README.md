# 05. 조건문과 반복문

## 🎯 학습 목표

- `if/else` 조건문을 사용한다
- `range`로 반복문을 작성한다
- `with`로 스코프를 변경한다
- 공백 제어(`{{-`, `-}}`)를 이해한다

---

## 📖 제어 구조 개요

| 구조 | 용도 |
|------|------|
| `if/else` | 조건에 따른 분기 |
| `range` | 리스트/맵 순회 |
| `with` | 스코프 변경 |
| `define/template` | 재사용 템플릿 (다음 장) |

---

## 🔨 실습 준비

```bash
cd 05-control-structures

mkdir -p controllab/templates

cat > controllab/Chart.yaml << 'EOF'
apiVersion: v2
name: controllab
description: Control structures lab
version: 0.1.0
EOF

cat > controllab/values.yaml << 'EOF'
# 앱 설정
app:
  name: myapp
  environment: development
  debug: true

# 기능 플래그
features:
  metrics: true
  tracing: false
  logging: true

# 서비스 설정
service:
  enabled: true
  type: ClusterIP
  port: 80
  annotations: {}

# Ingress 설정
ingress:
  enabled: false
  className: nginx
  hosts:
    - host: myapp.local
      paths:
        - path: /
          pathType: Prefix
        - path: /api
          pathType: Prefix
  tls: []

# 환경 변수
env:
  - name: APP_ENV
    value: development
  - name: LOG_LEVEL
    value: debug

# 레이블
labels:
  team: platform
  tier: backend
  version: v1

# 리소스
resources:
  requests:
    cpu: 100m
    memory: 128Mi
  limits:
    cpu: 200m
    memory: 256Mi

# 사용자 목록
users:
  - name: alice
    role: admin
    permissions:
      - read
      - write
      - delete
  - name: bob
    role: developer
    permissions:
      - read
      - write

# 빈 설정들 (조건문 테스트용)
emptyList: []
emptyMap: {}
emptyString: ""
nullValue: null
EOF
```

---

## 🔨 실습 1: if/else 기본

### 1-1. 기본 조건문

```bash
cat > controllab/templates/if-basic.yaml << 'EOF'
# ========================================
# if/else 기본 예제
# ========================================
apiVersion: v1
kind: ConfigMap
metadata:
  name: if-basic
data:
  # 단순 if
  {{- if .Values.app.debug }}
  debug_mode: "enabled"
  {{- end }}

  # if-else
  {{- if eq .Values.app.environment "production" }}
  log_level: "warn"
  {{- else }}
  log_level: "debug"
  {{- end }}

  # if-else if-else
  {{- if eq .Values.app.environment "production" }}
  replicas: "3"
  {{- else if eq .Values.app.environment "staging" }}
  replicas: "2"
  {{- else }}
  replicas: "1"
  {{- end }}

  # not 연산자
  {{- if not .Values.app.debug }}
  optimized: "true"
  {{- else }}
  optimized: "false"
  {{- end }}
EOF
```

```bash
helm template test controllab -s templates/if-basic.yaml
```

### 1-2. 비교 연산자

```bash
cat > controllab/templates/if-operators.yaml << 'EOF'
# ========================================
# 비교 연산자 예제
# ========================================
apiVersion: v1
kind: ConfigMap
metadata:
  name: if-operators
data:
  # eq - 같음
  is_dev: {{ eq .Values.app.environment "development" | quote }}
  
  # ne - 다름
  is_not_prod: {{ ne .Values.app.environment "production" | quote }}
  
  # lt, le, gt, ge - 숫자 비교
  port_check: {{ gt .Values.service.port 1024 | quote }}
  
  # and - 논리 AND
  {{- if and .Values.features.metrics .Values.features.logging }}
  observability: "full"
  {{- else }}
  observability: "partial"
  {{- end }}
  
  # or - 논리 OR
  {{- if or .Values.features.metrics .Values.features.tracing }}
  telemetry_enabled: "true"
  {{- else }}
  telemetry_enabled: "false"
  {{- end }}
  
  # 복합 조건
  {{- if and (eq .Values.app.environment "production") .Values.features.metrics }}
  production_metrics: "enabled"
  {{- end }}
EOF
```

```bash
helm template test controllab -s templates/if-operators.yaml
```

---

## 🔨 실습 2: 빈 값 처리

### 2-1. Falsy 값들

Go 템플릿에서 false로 평가되는 값들:
- `false` (boolean)
- `0` (number)
- `""` (empty string)
- `nil`, `null`
- `[]` (empty list)
- `{}` (empty map)

```bash
cat > controllab/templates/if-empty.yaml << 'EOF'
# ========================================
# 빈 값 처리 예제
# ========================================
apiVersion: v1
kind: ConfigMap
metadata:
  name: if-empty
data:
  # 빈 리스트 체크
  {{- if .Values.emptyList }}
  empty_list: "has items"
  {{- else }}
  empty_list: "is empty"
  {{- end }}

  # 빈 맵 체크
  {{- if .Values.emptyMap }}
  empty_map: "has keys"
  {{- else }}
  empty_map: "is empty"
  {{- end }}

  # 빈 문자열 체크
  {{- if .Values.emptyString }}
  empty_string: "has content"
  {{- else }}
  empty_string: "is empty"
  {{- end }}

  # null 체크
  {{- if .Values.nullValue }}
  null_value: "exists"
  {{- else }}
  null_value: "is null"
  {{- end }}

  # 존재하지 않는 키
  {{- if .Values.nonExistentKey }}
  non_existent: "exists"
  {{- else }}
  non_existent: "does not exist"
  {{- end }}

  # 안전한 빈 값 처리 패턴
  safe_default: {{ .Values.nonExistentKey | default "safe-default" | quote }}
EOF
```

```bash
helm template test controllab -s templates/if-empty.yaml
```

---

## 🔨 실습 3: range 기본

### 3-1. 리스트 순회

```bash
cat > controllab/templates/range-list.yaml << 'EOF'
# ========================================
# range - 리스트 순회
# ========================================
apiVersion: v1
kind: ConfigMap
metadata:
  name: range-list
data:
  # 기본 range (. 이 각 항목을 가리킴)
  features: |
    {{- range .Values.env }}
    - {{ .name }}: {{ .value }}
    {{- end }}

  # 인덱스와 값 함께
  indexed_labels: |
    {{- range $index, $item := .Values.env }}
    {{ $index }}: {{ $item.name }}={{ $item.value }}
    {{- end }}

  # 단순 리스트 (users의 permissions 같은)
  {{- range .Values.users }}
  {{ .name }}_permissions: {{ .permissions | join ", " | quote }}
  {{- end }}
EOF
```

```bash
helm template test controllab -s templates/range-list.yaml
```

### 3-2. 맵 순회

```bash
cat > controllab/templates/range-map.yaml << 'EOF'
# ========================================
# range - 맵 순회
# ========================================
apiVersion: v1
kind: ConfigMap
metadata:
  name: range-map
  labels:
    # 맵의 키-값 순회
    {{- range $key, $value := .Values.labels }}
    {{ $key }}: {{ $value | quote }}
    {{- end }}
data:
  # 키만 순회
  label_keys: {{ keys .Values.labels | join ", " | quote }}
  
  # 값만 순회
  label_values: {{ values .Values.labels | join ", " | quote }}
  
  # features 맵 순회 (boolean 값 처리)
  feature_status: |
    {{- range $feature, $enabled := .Values.features }}
    {{ $feature }}: {{ $enabled | ternary "ON" "OFF" }}
    {{- end }}
EOF
```

```bash
helm template test controllab -s templates/range-map.yaml
```

---

## 🔨 실습 4: 중첩 range

### 4-1. 복잡한 구조 순회

```bash
cat > controllab/templates/range-nested.yaml << 'EOF'
# ========================================
# 중첩 range
# ========================================
apiVersion: v1
kind: ConfigMap
metadata:
  name: range-nested
data:
  # users -> permissions 중첩 순회
  all_permissions: |
    {{- range .Values.users }}
    {{ .name }} ({{ .role }}):
      {{- range .permissions }}
      - {{ . }}
      {{- end }}
    {{- end }}

  # ingress hosts -> paths 중첩 순회
  {{- if .Values.ingress.enabled }}
  ingress_paths: |
    {{- range .Values.ingress.hosts }}
    Host: {{ .host }}
      {{- range .paths }}
      - {{ .path }} ({{ .pathType }})
      {{- end }}
    {{- end }}
  {{- end }}
EOF
```

```bash
helm template test controllab -s templates/range-nested.yaml
```

---

## 🔨 실습 5: with 스코프 변경

### 5-1. with 기본 사용

```bash
cat > controllab/templates/with-basic.yaml << 'EOF'
# ========================================
# with - 스코프 변경
# ========================================
apiVersion: v1
kind: ConfigMap
metadata:
  name: with-basic
data:
  # with 없이 (반복적인 .Values.app)
  without_with: |
    name: {{ .Values.app.name }}
    env: {{ .Values.app.environment }}
    debug: {{ .Values.app.debug }}

  # with 사용 (. 이 .Values.app을 가리킴)
  with_with: |
    {{- with .Values.app }}
    name: {{ .name }}
    env: {{ .environment }}
    debug: {{ .debug }}
    {{- end }}

  # with + 빈 값 체크 (동시에 존재 확인)
  {{- with .Values.service.annotations }}
  annotations_exist: "yes"
  {{- else }}
  annotations_exist: "no"
  {{- end }}
EOF
```

```bash
helm template test controllab -s templates/with-basic.yaml
```

### 5-2. with 안에서 루트 접근

```bash
cat > controllab/templates/with-root.yaml << 'EOF'
# ========================================
# with 안에서 $ 로 루트 접근
# ========================================
apiVersion: v1
kind: ConfigMap
metadata:
  name: with-root
data:
  {{- with .Values.app }}
  # with 안에서는 . 이 .Values.app
  app_name: {{ .name }}
  
  # $ 로 루트 접근
  release_name: {{ $.Release.Name }}
  namespace: {{ $.Release.Namespace }}
  
  # 다른 values 접근
  service_port: {{ $.Values.service.port | quote }}
  {{- end }}
EOF
```

```bash
helm template myrelease controllab -s templates/with-root.yaml --namespace myns
```

---

## 🔨 실습 6: 공백 제어

### 6-1. 공백 문제

```bash
cat > controllab/templates/whitespace-problem.yaml << 'EOF'
# ========================================
# 공백 문제 예제
# ========================================
apiVersion: v1
kind: ConfigMap
metadata:
  name: whitespace-problem
data:
  # 공백 제어 없이 - 빈 줄이 생김
  without_control: |
    {{ if .Values.app.debug }}
    debug: enabled
    {{ end }}
    {{ if .Values.features.metrics }}
    metrics: enabled
    {{ end }}
EOF
```

```bash
helm template test controllab -s templates/whitespace-problem.yaml
```

### 6-2. 공백 제어 적용

```bash
cat > controllab/templates/whitespace-fixed.yaml << 'EOF'
# ========================================
# 공백 제어 적용
# ========================================
apiVersion: v1
kind: ConfigMap
metadata:
  name: whitespace-fixed
data:
  # {{- 왼쪽 공백 제거
  # -}} 오른쪽 공백 제거
  with_control: |
    {{- if .Values.app.debug }}
    debug: enabled
    {{- end }}
    {{- if .Values.features.metrics }}
    metrics: enabled
    {{- end }}
EOF
```

```bash
helm template test controllab -s templates/whitespace-fixed.yaml
```

### 6-3. 공백 제어 가이드라인

```yaml
# 규칙 1: 블록 시작은 {{-
{{- if .condition }}

# 규칙 2: 블록 끝은 {{-
{{- end }}

# 규칙 3: 인라인 출력은 상황에 따라
key: {{ .value }}          # 일반적
key: {{- .value }}         # 앞 공백 제거 필요시
key: {{ .value -}}         # 뒤 공백 제거 필요시

# 규칙 4: nindent 사용 시 {{- 필수
labels:
  {{- toYaml .Values.labels | nindent 2 }}
```

---

## 🔨 실습 7: 실전 - Deployment 작성

### 7-1. 모든 제어구조 활용

```bash
cat > controllab/templates/deployment.yaml << 'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}-{{ .Values.app.name }}
  labels:
    app: {{ .Values.app.name }}
    {{- range $key, $value := .Values.labels }}
    {{ $key }}: {{ $value | quote }}
    {{- end }}
spec:
  {{- if eq .Values.app.environment "production" }}
  replicas: 3
  {{- else if eq .Values.app.environment "staging" }}
  replicas: 2
  {{- else }}
  replicas: 1
  {{- end }}
  selector:
    matchLabels:
      app: {{ .Values.app.name }}
  template:
    metadata:
      labels:
        app: {{ .Values.app.name }}
    spec:
      containers:
        - name: {{ .Values.app.name }}
          image: nginx:latest
          {{- with .Values.resources }}
          resources:
            {{- toYaml . | nindent 12 }}
          {{- end }}
          {{- if .Values.env }}
          env:
            {{- range .Values.env }}
            - name: {{ .name }}
              value: {{ .value | quote }}
            {{- end }}
            {{- if .Values.app.debug }}
            - name: DEBUG
              value: "true"
            {{- end }}
          {{- end }}
          ports:
            - containerPort: 80
          {{- if .Values.features.logging }}
          volumeMounts:
            - name: logs
              mountPath: /var/log/app
          {{- end }}
      {{- if .Values.features.logging }}
      volumes:
        - name: logs
          emptyDir: {}
      {{- end }}
EOF
```

```bash
helm template myapp controllab -s templates/deployment.yaml
```

### 7-2. Ingress (조건부 생성)

```bash
cat > controllab/templates/ingress.yaml << 'EOF'
{{- if .Values.ingress.enabled }}
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: {{ .Release.Name }}-ingress
  {{- with .Values.ingress.annotations }}
  annotations:
    {{- toYaml . | nindent 4 }}
  {{- end }}
spec:
  {{- if .Values.ingress.className }}
  ingressClassName: {{ .Values.ingress.className }}
  {{- end }}
  {{- if .Values.ingress.tls }}
  tls:
    {{- range .Values.ingress.tls }}
    - hosts:
        {{- range .hosts }}
        - {{ . | quote }}
        {{- end }}
      secretName: {{ .secretName }}
    {{- end }}
  {{- end }}
  rules:
    {{- range .Values.ingress.hosts }}
    - host: {{ .host | quote }}
      http:
        paths:
          {{- range .paths }}
          - path: {{ .path }}
            pathType: {{ .pathType }}
            backend:
              service:
                name: {{ $.Release.Name }}-svc
                port:
                  number: {{ $.Values.service.port }}
          {{- end }}
    {{- end }}
{{- end }}
EOF
```

```bash
# ingress.enabled가 false라 출력 없음
helm template myapp controllab -s templates/ingress.yaml

# enabled 설정
helm template myapp controllab -s templates/ingress.yaml --set ingress.enabled=true
```

---

## ✅ 체크리스트

- [ ] `if/else if/else` 조건문을 작성할 수 있다
- [ ] `eq`, `ne`, `and`, `or`, `not` 연산자를 사용할 수 있다
- [ ] `range`로 리스트와 맵을 순회할 수 있다
- [ ] `with`로 스코프를 변경하고 `$`로 루트에 접근할 수 있다
- [ ] `{{-`와 `-}}`로 공백을 제어할 수 있다

---

## 🧹 정리

```bash
rm -rf controllab
```

---

## ➡️ 다음 단계

[06. Named Templates과 Helpers](../06-named-templates/README.md)
