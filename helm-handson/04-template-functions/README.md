# 04. 템플릿 함수와 파이프라인

## 🎯 학습 목표

- Go 템플릿 함수를 이해하고 활용한다
- 파이프라인(`|`)으로 함수를 체이닝한다
- Sprig 라이브러리 함수를 사용한다
- 실전에서 자주 쓰이는 함수들을 익힌다

---

## 📖 템플릿 함수란?

Helm 템플릿은 Go 템플릿 + [Sprig 라이브러리](http://masterminds.github.io/sprig/)를 사용합니다.

```yaml
# 함수 호출 방법 2가지

# 1. 함수명 인자1 인자2
{{ quote .Values.name }}

# 2. 파이프라인 (권장)
{{ .Values.name | quote }}
```

---

## 🔨 실습 준비

```bash
cd 04-template-functions

mkdir -p funclab/templates

cat > funclab/Chart.yaml << 'EOF'
apiVersion: v2
name: funclab
description: Template functions lab
version: 0.1.0
EOF

cat > funclab/values.yaml << 'EOF'
app:
  name: myapp
  version: "1.0.0"
  
environment: development

labels:
  team: platform
  tier: backend

resources:
  cpu: 100m
  memory: 128Mi

users:
  - name: alice
    role: admin
  - name: bob
    role: developer
  - name: charlie
    role: viewer

config:
  debug: true
  timeout: 30
  features:
    - logging
    - metrics
    - tracing
EOF
```

---

## 🔨 실습 1: 문자열 함수

### 1-1. 기본 문자열 함수

```bash
cat > funclab/templates/string-functions.yaml << 'EOF'
# ========================================
# 문자열 함수 예제
# ========================================
apiVersion: v1
kind: ConfigMap
metadata:
  name: string-demo
data:
  # quote - 따옴표 추가
  quoted: {{ .Values.app.name | quote }}
  
  # upper / lower - 대소문자 변환
  upper: {{ .Values.app.name | upper }}
  lower: {{ .Values.environment | lower }}
  
  # title - 첫 글자 대문자
  title: {{ .Values.environment | title }}
  
  # trim - 공백 제거
  trimmed: {{ "  hello world  " | trim | quote }}
  
  # replace - 문자열 치환
  replaced: {{ .Values.app.name | replace "app" "application" }}
  
  # contains - 포함 여부 (boolean)
  contains_dev: {{ contains "dev" .Values.environment | quote }}
  
  # hasPrefix / hasSuffix
  has_prefix: {{ hasPrefix "dev" .Values.environment | quote }}
  
  # trunc - 문자열 자르기
  truncated: {{ .Values.environment | trunc 3 }}
  
  # default - 기본값
  with_default: {{ .Values.missing | default "default-value" }}
  
  # printf - 포맷팅
  formatted: {{ printf "%s-v%s" .Values.app.name .Values.app.version }}
EOF
```

```bash
helm template test funclab -s templates/string-functions.yaml
```

---

## 🔨 실습 2: 숫자 함수

### 2-1. 숫자 관련 함수

```bash
cat > funclab/templates/number-functions.yaml << 'EOF'
# ========================================
# 숫자 함수 예제
# ========================================
apiVersion: v1
kind: ConfigMap
metadata:
  name: number-demo
data:
  # add - 덧셈
  add_result: {{ add 1 2 3 | quote }}
  
  # sub - 뺄셈
  sub_result: {{ sub 10 3 | quote }}
  
  # mul - 곱셈
  mul_result: {{ mul 3 4 | quote }}
  
  # div - 나눗셈
  div_result: {{ div 10 3 | quote }}
  
  # mod - 나머지
  mod_result: {{ mod 10 3 | quote }}
  
  # max / min
  max_result: {{ max 1 5 3 | quote }}
  min_result: {{ min 1 5 3 | quote }}
  
  # ceil / floor / round
  ceil_result: {{ 3.7 | ceil | quote }}
  floor_result: {{ 3.7 | floor | quote }}
  
  # int / int64 / float64 - 타입 변환
  int_convert: {{ "42" | int | quote }}
EOF
```

```bash
helm template test funclab -s templates/number-functions.yaml
```

---

## 🔨 실습 3: 리스트/딕셔너리 함수

### 3-1. 컬렉션 함수

```bash
cat > funclab/templates/collection-functions.yaml << 'EOF'
# ========================================
# 컬렉션 함수 예제
# ========================================
apiVersion: v1
kind: ConfigMap
metadata:
  name: collection-demo
data:
  # list - 리스트 생성
  new_list: {{ list "a" "b" "c" | toJson | quote }}
  
  # first / last
  first_item: {{ first .Values.config.features }}
  last_item: {{ last .Values.config.features }}
  
  # rest - 첫 번째 제외한 나머지
  rest_items: {{ rest .Values.config.features | toJson | quote }}
  
  # len - 길이
  list_length: {{ len .Values.config.features | quote }}
  
  # has - 포함 여부
  has_logging: {{ has "logging" .Values.config.features | quote }}
  
  # concat - 리스트 합치기
  merged: {{ concat .Values.config.features (list "auth") | toJson | quote }}
  
  # uniq - 중복 제거
  unique: {{ list "a" "b" "a" "c" | uniq | toJson | quote }}
  
  # sortAlpha - 정렬
  sorted: {{ .Values.config.features | sortAlpha | toJson | quote }}
  
  # dict - 딕셔너리 생성
  new_dict: {{ dict "key1" "value1" "key2" "value2" | toJson | quote }}
  
  # keys / values
  label_keys: {{ keys .Values.labels | toJson | quote }}
  label_values: {{ values .Values.labels | toJson | quote }}
  
  # merge - 딕셔너리 병합
  merged_dict: {{ merge (dict "new" "value") .Values.labels | toJson | quote }}
  
  # pluck - 리스트에서 특정 키 추출
  user_names: {{ .Values.users | pluck "name" | toJson | quote }}
  user_roles: {{ .Values.users | pluck "role" | toJson | quote }}
EOF
```

```bash
helm template test funclab -s templates/collection-functions.yaml
```

---

## 🔨 실습 4: 타입 변환 함수

### 4-1. 변환 함수

```bash
cat > funclab/templates/conversion-functions.yaml << 'EOF'
# ========================================
# 타입 변환 함수 예제
# ========================================
apiVersion: v1
kind: ConfigMap
metadata:
  name: conversion-demo
data:
  # toYaml - YAML 문자열로 변환
  as_yaml: |
{{ .Values.labels | toYaml | indent 4 }}

  # toJson - JSON 문자열로 변환
  as_json: {{ .Values.labels | toJson | quote }}
  
  # toPrettyJson - 예쁜 JSON
  as_pretty_json: |
{{ .Values.labels | toPrettyJson | indent 4 }}

  # toString
  as_string: {{ .Values.config.timeout | toString | quote }}
  
  # toStrings - 리스트의 모든 항목을 문자열로
  strings_list: {{ list 1 2 3 | toStrings | toJson | quote }}
EOF
```

```bash
helm template test funclab -s templates/conversion-functions.yaml
```

---

## 🔨 실습 5: 날짜/시간 함수

### 5-1. 시간 관련 함수

```bash
cat > funclab/templates/date-functions.yaml << 'EOF'
# ========================================
# 날짜/시간 함수 예제
# ========================================
apiVersion: v1
kind: ConfigMap
metadata:
  name: date-demo
  annotations:
    # now - 현재 시간
    generated-at: {{ now | date "2006-01-02 15:04:05" | quote }}
    
    # dateModify - 시간 조정
    expires-at: {{ now | dateModify "+24h" | date "2006-01-02" | quote }}
    
data:
  # date format (Go 날짜 포맷 사용)
  date_iso: {{ now | date "2006-01-02T15:04:05Z07:00" | quote }}
  date_short: {{ now | date "Jan 2, 2006" | quote }}
  date_unix: {{ now | unixEpoch | quote }}
EOF
```

```bash
helm template test funclab -s templates/date-functions.yaml
```

**Go 날짜 포맷 참고:**
- 2006 = 년도, 01 = 월, 02 = 일
- 15 = 시(24h), 04 = 분, 05 = 초

---

## 🔨 실습 6: 인코딩 함수

### 6-1. 인코딩 관련

```bash
cat > funclab/templates/encoding-functions.yaml << 'EOF'
# ========================================
# 인코딩 함수 예제
# ========================================
apiVersion: v1
kind: Secret
metadata:
  name: encoding-demo
type: Opaque
data:
  # b64enc - Base64 인코딩
  password: {{ "my-secret-password" | b64enc }}
  api-key: {{ "sk-1234567890" | b64enc }}

---
apiVersion: v1
kind: ConfigMap
metadata:
  name: encoding-demo-cm
data:
  # sha256sum - 해시
  config_hash: {{ .Values.config | toJson | sha256sum | trunc 8 | quote }}
  
  # adler32sum - 빠른 체크섬
  quick_hash: {{ .Values.app.name | adler32sum | quote }}
EOF
```

```bash
helm template test funclab -s templates/encoding-functions.yaml
```

---

## 🔨 실습 7: 파이프라인 체이닝

### 7-1. 여러 함수 연결

```bash
cat > funclab/templates/pipeline-demo.yaml << 'EOF'
# ========================================
# 파이프라인 체이닝 예제
# ========================================
apiVersion: v1
kind: ConfigMap
metadata:
  name: pipeline-demo
data:
  # 여러 함수 연결
  # .Values.app.name -> upper -> trunc 5 -> quote
  example1: {{ .Values.app.name | upper | trunc 5 | quote }}
  
  # 빈 값 처리 파이프라인
  # .Values.missing -> default "N/A" -> upper -> quote
  example2: {{ .Values.missing | default "N/A" | upper | quote }}
  
  # 리스트 처리 파이프라인
  # features -> sortAlpha -> join "," -> quote
  example3: {{ .Values.config.features | sortAlpha | join ", " | quote }}
  
  # 레이블 생성 파이프라인
  release_label: {{ printf "%s-%s" .Release.Name .Values.app.name | lower | trunc 63 | quote }}
  
  # 복잡한 파이프라인
  # app.name -> printf -> sha256sum -> trunc 8
  config_hash: {{ printf "%s-%s" .Values.app.name .Values.app.version | sha256sum | trunc 8 | quote }}
EOF
```

```bash
helm template myrelease funclab -s templates/pipeline-demo.yaml
```

---

## 🔨 실습 8: 실전 - Deployment에 적용

### 8-1. 함수를 활용한 Deployment

```bash
cat > funclab/templates/deployment.yaml << 'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}-{{ .Values.app.name | lower | trunc 20 }}
  labels:
    app.kubernetes.io/name: {{ .Values.app.name | quote }}
    app.kubernetes.io/version: {{ .Values.app.version | quote }}
    app.kubernetes.io/environment: {{ .Values.environment | lower }}
    {{- range $key, $value := .Values.labels }}
    {{ $key }}: {{ $value | quote }}
    {{- end }}
  annotations:
    checksum/config: {{ .Values.config | toJson | sha256sum | trunc 16 | quote }}
    generated-at: {{ now | date "2006-01-02T15:04:05Z" | quote }}
spec:
  replicas: {{ eq .Values.environment "production" | ternary 3 1 }}
  selector:
    matchLabels:
      app: {{ .Release.Name }}-{{ .Values.app.name | lower | trunc 20 }}
  template:
    metadata:
      labels:
        app: {{ .Release.Name }}-{{ .Values.app.name | lower | trunc 20 }}
    spec:
      containers:
        - name: {{ .Values.app.name | lower }}
          image: "nginx:{{ .Values.app.version }}"
          resources:
            requests:
              cpu: {{ .Values.resources.cpu | default "100m" }}
              memory: {{ .Values.resources.memory | default "128Mi" }}
          env:
            - name: APP_ENV
              value: {{ .Values.environment | upper | quote }}
            - name: APP_NAME
              value: {{ .Values.app.name | title | quote }}
            - name: ENABLED_FEATURES
              value: {{ .Values.config.features | join "," | quote }}
EOF
```

```bash
helm template myapp funclab -s templates/deployment.yaml
```

---

## 📖 자주 사용하는 함수 요약

| 함수 | 용도 | 예시 |
|------|------|------|
| `quote` | 문자열 인용 | `{{ .Values.name \| quote }}` |
| `default` | 기본값 | `{{ .Values.x \| default "abc" }}` |
| `lower/upper` | 대소문자 | `{{ .Values.env \| lower }}` |
| `trunc` | 자르기 | `{{ .Values.name \| trunc 63 }}` |
| `trim` | 공백 제거 | `{{ .Values.x \| trim }}` |
| `printf` | 포맷팅 | `{{ printf "%s-%s" .a .b }}` |
| `toYaml` | YAML 변환 | `{{ .Values.x \| toYaml }}` |
| `nindent` | 들여쓰기 | `{{ .Values.x \| nindent 4 }}` |
| `b64enc` | Base64 | `{{ "secret" \| b64enc }}` |
| `sha256sum` | 해시 | `{{ .Values.x \| sha256sum }}` |
| `join` | 리스트 합침 | `{{ .list \| join "," }}` |
| `ternary` | 삼항 연산 | `{{ eq .a "b" \| ternary "yes" "no" }}` |

---

## ✅ 체크리스트

- [ ] `quote`, `default`, `lower`, `upper` 함수를 사용할 수 있다
- [ ] 파이프라인으로 여러 함수를 체이닝할 수 있다
- [ ] `toYaml`, `nindent`로 YAML 블록을 처리할 수 있다
- [ ] `b64enc`로 Secret을 생성할 수 있다
- [ ] Sprig 문서에서 필요한 함수를 찾을 수 있다

---

## 🧹 정리

```bash
rm -rf funclab/templates/*.yaml
# funclab 디렉토리는 다음 실습을 위해 유지
```

---

## ➡️ 다음 단계

[05. 조건문과 반복문](../05-control-structures/README.md)
