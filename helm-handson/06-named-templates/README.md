# 06. Named Templates과 Helpers

## 🎯 학습 목표

- `define`과 `template`로 재사용 템플릿을 만든다
- `_helpers.tpl` 파일을 이해하고 활용한다
- `include` 함수를 사용한다
- 실전 helper 패턴을 익힌다

---

## 📖 왜 Named Templates?

```yaml
# 문제: 중복 코드
metadata:
  labels:
    app: {{ .Values.app.name }}
    chart: {{ .Chart.Name }}
    release: {{ .Release.Name }}

# 모든 파일에서 반복...
```

**해결: Named Template으로 한 번만 정의하고 재사용**

---

## 🔨 실습 준비

```bash
cd 06-named-templates

mkdir -p helperlab/templates

cat > helperlab/Chart.yaml << 'EOF'
apiVersion: v2
name: helperlab
description: Named templates lab
version: 0.1.0
appVersion: "1.0.0"
EOF

cat > helperlab/values.yaml << 'EOF'
app:
  name: myapp
  component: backend

image:
  repository: nginx
  tag: "1.24"
  pullPolicy: IfNotPresent

replicaCount: 1

service:
  type: ClusterIP
  port: 80

resources:
  requests:
    cpu: 100m
    memory: 128Mi
  limits:
    cpu: 200m
    memory: 256Mi

podAnnotations: {}

nodeSelector: {}

tolerations: []

affinity: {}
EOF
```

---

## 🔨 실습 1: define과 template 기본

### 1-1. 기본 Named Template

```bash
cat > helperlab/templates/basic-named.yaml << 'EOF'
{{/* 
Named Template 정의
define "이름" 과 end 사이에 템플릿 내용 작성
*/}}

{{- define "mytemplate.greeting" -}}
Hello from Named Template!
{{- end -}}

---
apiVersion: v1
kind: ConfigMap
metadata:
  name: basic-named
data:
  # template으로 호출 (. 은 현재 스코프 전달)
  greeting1: {{ template "mytemplate.greeting" . }}
  
  # include로 호출 (파이프라인 사용 가능 - 권장)
  greeting2: {{ include "mytemplate.greeting" . | quote }}
EOF
```

```bash
helm template test helperlab -s templates/basic-named.yaml
```

---

## 🔨 실습 2: _helpers.tpl 파일

### 2-1. helpers 파일 생성

`_`로 시작하는 파일은 Kubernetes 리소스로 렌더링되지 않음

```bash
cat > helperlab/templates/_helpers.tpl << 'EOF'
{{/*
========================================
Chart Name과 Version
========================================
*/}}
{{- define "helperlab.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
========================================
릴리스의 전체 이름 생성
이름 충돌 방지를 위해 release name 포함
========================================
*/}}
{{- define "helperlab.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{/*
========================================
공통 레이블
========================================
*/}}
{{- define "helperlab.labels" -}}
helm.sh/chart: {{ include "helperlab.chart" . }}
app.kubernetes.io/name: {{ .Values.app.name }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- if .Values.app.component }}
app.kubernetes.io/component: {{ .Values.app.component }}
{{- end }}
{{- end }}

{{/*
========================================
셀렉터 레이블 (labels의 서브셋)
========================================
*/}}
{{- define "helperlab.selectorLabels" -}}
app.kubernetes.io/name: {{ .Values.app.name }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}

{{/*
========================================
이미지 문자열 생성
========================================
*/}}
{{- define "helperlab.image" -}}
{{- printf "%s:%s" .Values.image.repository .Values.image.tag }}
{{- end }}

{{/*
========================================
ServiceAccount 이름
========================================
*/}}
{{- define "helperlab.serviceAccountName" -}}
{{- if .Values.serviceAccount.create }}
{{- default (include "helperlab.fullname" .) .Values.serviceAccount.name }}
{{- else }}
{{- default "default" .Values.serviceAccount.name }}
{{- end }}
{{- end }}
EOF
```

---

## 🔨 실습 3: Helpers 사용하기

### 3-1. Deployment에서 사용

```bash
cat > helperlab/templates/deployment.yaml << 'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ include "helperlab.fullname" . }}
  labels:
    {{- include "helperlab.labels" . | nindent 4 }}
spec:
  replicas: {{ .Values.replicaCount }}
  selector:
    matchLabels:
      {{- include "helperlab.selectorLabels" . | nindent 6 }}
  template:
    metadata:
      {{- with .Values.podAnnotations }}
      annotations:
        {{- toYaml . | nindent 8 }}
      {{- end }}
      labels:
        {{- include "helperlab.selectorLabels" . | nindent 8 }}
    spec:
      containers:
        - name: {{ .Values.app.name }}
          image: {{ include "helperlab.image" . | quote }}
          imagePullPolicy: {{ .Values.image.pullPolicy }}
          ports:
            - name: http
              containerPort: 80
          {{- with .Values.resources }}
          resources:
            {{- toYaml . | nindent 12 }}
          {{- end }}
      {{- with .Values.nodeSelector }}
      nodeSelector:
        {{- toYaml . | nindent 8 }}
      {{- end }}
      {{- with .Values.affinity }}
      affinity:
        {{- toYaml . | nindent 8 }}
      {{- end }}
      {{- with .Values.tolerations }}
      tolerations:
        {{- toYaml . | nindent 8 }}
      {{- end }}
EOF
```

```bash
helm template myrelease helperlab -s templates/deployment.yaml
```

### 3-2. Service에서 사용

```bash
cat > helperlab/templates/service.yaml << 'EOF'
apiVersion: v1
kind: Service
metadata:
  name: {{ include "helperlab.fullname" . }}
  labels:
    {{- include "helperlab.labels" . | nindent 4 }}
spec:
  type: {{ .Values.service.type }}
  ports:
    - port: {{ .Values.service.port }}
      targetPort: http
      protocol: TCP
      name: http
  selector:
    {{- include "helperlab.selectorLabels" . | nindent 4 }}
EOF
```

```bash
helm template myrelease helperlab -s templates/service.yaml
```

---

## 🔨 실습 4: template vs include

### 4-1. 차이점

```bash
cat > helperlab/templates/template-vs-include.yaml << 'EOF'
{{/* 
template vs include 비교
*/}}

{{- define "demo.content" -}}
key1: value1
key2: value2
{{- end -}}

---
apiVersion: v1
kind: ConfigMap
metadata:
  name: template-vs-include
data:
  # template: 파이프라인 사용 불가
  using_template: |
{{ template "demo.content" . }}

  # include: 파이프라인 사용 가능 (권장!)
  using_include: |
{{ include "demo.content" . | indent 4 }}

  # include + nindent (가장 많이 쓰는 패턴)
  using_nindent: |
{{- include "demo.content" . | nindent 4 }}
EOF
```

```bash
helm template test helperlab -s templates/template-vs-include.yaml
```

**결론: 항상 `include` 사용 (파이프라인 활용 가능)**

---

## 🔨 실습 5: 매개변수 전달

### 5-1. 스코프 전달

```bash
cat > helperlab/templates/scope-passing.yaml << 'EOF'
{{/*
다양한 스코프 전달 예제
*/}}

{{- define "demo.showScope" -}}
Release: {{ .Release.Name }}
Value: {{ .customValue | default "not provided" }}
{{- end -}}

---
apiVersion: v1
kind: ConfigMap
metadata:
  name: scope-passing
data:
  # 전체 스코프 전달
  with_root_scope: |
{{ include "demo.showScope" . | indent 4 }}

  # dict로 커스텀 스코프 생성
  with_custom_scope: |
{{ include "demo.showScope" (dict "Release" .Release "customValue" "my-custom-value") | indent 4 }}

  # merge로 스코프 확장
  with_merged_scope: |
{{ include "demo.showScope" (merge (dict "customValue" "extended") .) | indent 4 }}
EOF
```

```bash
helm template myrelease helperlab -s templates/scope-passing.yaml
```

---

## 🔨 실습 6: 실전 Helper 패턴

### 6-1. 고급 Helpers 추가

```bash
cat >> helperlab/templates/_helpers.tpl << 'EOF'

{{/*
========================================
리소스 이름에 suffix 추가
사용: {{ include "helperlab.resourceName" (dict "root" . "suffix" "db") }}
========================================
*/}}
{{- define "helperlab.resourceName" -}}
{{- printf "%s-%s" (include "helperlab.fullname" .root) .suffix | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
========================================
환경별 레플리카 수
========================================
*/}}
{{- define "helperlab.replicas" -}}
{{- if eq .Values.environment "production" }}
{{- 3 }}
{{- else if eq .Values.environment "staging" }}
{{- 2 }}
{{- else }}
{{- 1 }}
{{- end }}
{{- end }}

{{/*
========================================
체크섬 어노테이션 (ConfigMap 변경 시 재시작)
========================================
*/}}
{{- define "helperlab.checksumAnnotation" -}}
{{- if .Values.config }}
checksum/config: {{ .Values.config | toJson | sha256sum | trunc 16 }}
{{- end }}
{{- end }}

{{/*
========================================
공통 환경변수
========================================
*/}}
{{- define "helperlab.commonEnv" -}}
- name: APP_NAME
  value: {{ .Values.app.name | quote }}
- name: RELEASE_NAME
  value: {{ .Release.Name | quote }}
- name: NAMESPACE
  valueFrom:
    fieldRef:
      fieldPath: metadata.namespace
{{- end }}

{{/*
========================================
보안 컨텍스트
========================================
*/}}
{{- define "helperlab.securityContext" -}}
runAsNonRoot: true
runAsUser: 1000
readOnlyRootFilesystem: true
allowPrivilegeEscalation: false
capabilities:
  drop:
    - ALL
{{- end }}

{{/*
========================================
Liveness/Readiness Probe (HTTP)
========================================
*/}}
{{- define "helperlab.httpProbe" -}}
httpGet:
  path: {{ .path | default "/health" }}
  port: {{ .port | default "http" }}
initialDelaySeconds: {{ .initialDelay | default 10 }}
periodSeconds: {{ .period | default 10 }}
timeoutSeconds: {{ .timeout | default 5 }}
failureThreshold: {{ .failures | default 3 }}
{{- end }}
EOF
```

### 6-2. 고급 Helper 사용

```bash
cat > helperlab/templates/advanced-deployment.yaml << 'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ include "helperlab.fullname" . }}
  labels:
    {{- include "helperlab.labels" . | nindent 4 }}
spec:
  replicas: {{ .Values.replicaCount }}
  selector:
    matchLabels:
      {{- include "helperlab.selectorLabels" . | nindent 6 }}
  template:
    metadata:
      annotations:
        {{- include "helperlab.checksumAnnotation" . | nindent 8 }}
      labels:
        {{- include "helperlab.selectorLabels" . | nindent 8 }}
    spec:
      containers:
        - name: {{ .Values.app.name }}
          image: {{ include "helperlab.image" . | quote }}
          imagePullPolicy: {{ .Values.image.pullPolicy }}
          securityContext:
            {{- include "helperlab.securityContext" . | nindent 12 }}
          ports:
            - name: http
              containerPort: 80
          env:
            {{- include "helperlab.commonEnv" . | nindent 12 }}
          livenessProbe:
            {{- include "helperlab.httpProbe" (dict "path" "/healthz" "port" "http" "initialDelay" 15) | nindent 12 }}
          readinessProbe:
            {{- include "helperlab.httpProbe" (dict "path" "/ready" "port" "http" "initialDelay" 5) | nindent 12 }}
          resources:
            {{- toYaml .Values.resources | nindent 12 }}
EOF
```

```bash
helm template myapp helperlab -s templates/advanced-deployment.yaml
```

---

## 🔨 실습 7: NOTES.txt에서 Helper 사용

```bash
cat > helperlab/templates/NOTES.txt << 'EOF'
🎉 {{ include "helperlab.fullname" . }} 배포 완료!

릴리스 정보:
  - 이름: {{ .Release.Name }}
  - 네임스페이스: {{ .Release.Namespace }}
  - Chart: {{ include "helperlab.chart" . }}

서비스 접근 방법:

{{- if eq .Values.service.type "ClusterIP" }}
  kubectl port-forward svc/{{ include "helperlab.fullname" . }} {{ .Values.service.port }}:{{ .Values.service.port }} -n {{ .Release.Namespace }}
  
  그 후: http://localhost:{{ .Values.service.port }}
{{- else if eq .Values.service.type "NodePort" }}
  export NODE_PORT=$(kubectl get -n {{ .Release.Namespace }} svc {{ include "helperlab.fullname" . }} -o jsonpath="{.spec.ports[0].nodePort}")
  export NODE_IP=$(kubectl get nodes -o jsonpath="{.items[0].status.addresses[0].address}")
  
  접속: http://$NODE_IP:$NODE_PORT
{{- else if eq .Values.service.type "LoadBalancer" }}
  export SERVICE_IP=$(kubectl get svc -n {{ .Release.Namespace }} {{ include "helperlab.fullname" . }} -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
  
  접속: http://$SERVICE_IP:{{ .Values.service.port }}
{{- end }}
EOF
```

```bash
helm template myapp helperlab
```

---

## 📖 Helper 작명 컨벤션

```
chartname.helperName
```

| 예시 | 용도 |
|------|------|
| `myapp.fullname` | 전체 리소스 이름 |
| `myapp.name` | 앱 이름 |
| `myapp.chart` | Chart 이름-버전 |
| `myapp.labels` | 공통 레이블 |
| `myapp.selectorLabels` | 셀렉터 레이블 |
| `myapp.image` | 이미지 문자열 |
| `myapp.serviceAccountName` | SA 이름 |

---

## 📖 실전 팁

### 1. 기본 생성 Chart 참고

```bash
helm create reference-chart
cat reference-chart/templates/_helpers.tpl
# 잘 만들어진 helper 예시 확인
rm -rf reference-chart
```

### 2. 네이밍 충돌 방지

```yaml
# Chart 이름을 prefix로 항상 사용
{{- define "myapp.labels" -}}
{{- define "myapp.fullname" -}}
```

### 3. 문서화

```yaml
{{/*
함수 설명
사용법: {{ include "myapp.helper" . }}
반환: 문자열
*/}}
```

---

## ✅ 체크리스트

- [ ] `define`으로 Named Template을 정의할 수 있다
- [ ] `include`로 Named Template을 호출할 수 있다
- [ ] `_helpers.tpl` 파일의 역할을 이해했다
- [ ] `include`와 `template`의 차이를 안다
- [ ] 실전에서 자주 쓰이는 helper 패턴을 익혔다

---

## 🧹 정리

```bash
rm -rf helperlab
rm -f helperlab/templates/basic-named.yaml
rm -f helperlab/templates/template-vs-include.yaml
rm -f helperlab/templates/scope-passing.yaml
```

---

## ➡️ 다음 단계

[07. Dependencies - Chart 의존성 관리](../07-dependencies/README.md)
