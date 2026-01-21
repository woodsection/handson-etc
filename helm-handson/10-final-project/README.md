# 10. 실전 프로젝트 - 3-Tier 애플리케이션 배포

## 🎯 학습 목표

- 지금까지 배운 모든 것을 종합 활용한다
- 실제 운영 환경 수준의 Chart를 작성한다
- Frontend + Backend + Database 구조를 구현한다
- 환경별 설정 분리를 실습한다

---

## 📖 프로젝트 개요

### 아키텍처

```
┌─────────────────────────────────────────────────────────────┐
│                        Ingress                               │
│                    (myapp.local)                             │
└─────────────────────────┬───────────────────────────────────┘
                          │
          ┌───────────────┴───────────────┐
          │                               │
          ▼                               ▼
┌─────────────────┐             ┌─────────────────┐
│    Frontend     │             │     Backend     │
│    (Nginx)      │────────────▶│    (API App)    │
│    Port 80      │             │    Port 3000    │
└─────────────────┘             └────────┬────────┘
                                         │
                                         ▼
                                ┌─────────────────┐
                                │    Database     │
                                │    (Redis)      │
                                │    Port 6379    │
                                └─────────────────┘
```

---

## 🔨 실습 1: Chart 구조 생성

```bash
cd 10-final-project

# 메인 Chart 생성
mkdir -p three-tier-app/{templates/tests,charts}

# 디렉토리 구조 확인
tree three-tier-app 2>/dev/null || ls -la three-tier-app
```

---

## 🔨 실습 2: Chart.yaml 작성

```bash
cat > three-tier-app/Chart.yaml << 'EOF'
apiVersion: v2
name: three-tier-app
description: A production-ready 3-tier application chart
version: 1.0.0
appVersion: "1.0.0"
type: application

keywords:
  - nginx
  - redis
  - 3-tier

maintainers:
  - name: Your Name
    email: your.email@example.com

dependencies:
  - name: redis
    version: "18.x.x"
    repository: https://charts.bitnami.com/bitnami
    condition: redis.enabled
EOF
```

---

## 🔨 실습 3: values.yaml 작성

```bash
cat > three-tier-app/values.yaml << 'EOF'
# ==========================================================
# Global Settings
# ==========================================================
global:
  environment: development
  imageRegistry: ""

# ==========================================================
# Frontend Configuration
# ==========================================================
frontend:
  enabled: true
  name: frontend
  
  replicaCount: 1
  
  image:
    repository: nginx
    tag: "1.24-alpine"
    pullPolicy: IfNotPresent
  
  service:
    type: ClusterIP
    port: 80
  
  resources:
    requests:
      cpu: 50m
      memory: 64Mi
    limits:
      cpu: 100m
      memory: 128Mi
  
  # Nginx 설정
  config:
    workerProcesses: auto
    workerConnections: 1024

# ==========================================================
# Backend Configuration
# ==========================================================
backend:
  enabled: true
  name: backend
  
  replicaCount: 1
  
  image:
    repository: hashicorp/http-echo
    tag: "latest"
    pullPolicy: IfNotPresent
  
  service:
    type: ClusterIP
    port: 3000
  
  resources:
    requests:
      cpu: 100m
      memory: 128Mi
    limits:
      cpu: 200m
      memory: 256Mi
  
  env:
    - name: PORT
      value: "3000"
    - name: MESSAGE
      value: "Hello from Backend!"

# ==========================================================
# Redis Configuration (Dependency)
# ==========================================================
redis:
  enabled: true
  architecture: standalone
  auth:
    enabled: false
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

# ==========================================================
# Ingress Configuration
# ==========================================================
ingress:
  enabled: false
  className: nginx
  annotations: {}
  hosts:
    - host: myapp.local
      paths:
        - path: /
          pathType: Prefix
          service: frontend
        - path: /api
          pathType: Prefix
          service: backend
  tls: []

# ==========================================================
# Common Settings
# ==========================================================
podAnnotations: {}

nodeSelector: {}

tolerations: []

affinity: {}
EOF
```

---

## 🔨 실습 4: _helpers.tpl 작성

```bash
cat > three-tier-app/templates/_helpers.tpl << 'EOF'
{{/*
================================================================
Chart 이름
================================================================
*/}}
{{- define "three-tier-app.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
================================================================
전체 이름 (release name + chart name)
================================================================
*/}}
{{- define "three-tier-app.fullname" -}}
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
================================================================
Chart 버전 레이블
================================================================
*/}}
{{- define "three-tier-app.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
================================================================
공통 레이블
================================================================
*/}}
{{- define "three-tier-app.labels" -}}
helm.sh/chart: {{ include "three-tier-app.chart" . }}
{{ include "three-tier-app.selectorLabels" . }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
app.kubernetes.io/environment: {{ .Values.global.environment }}
{{- end }}

{{/*
================================================================
셀렉터 레이블
================================================================
*/}}
{{- define "three-tier-app.selectorLabels" -}}
app.kubernetes.io/name: {{ include "three-tier-app.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}

{{/*
================================================================
컴포넌트별 전체 이름
사용: {{ include "three-tier-app.componentName" (dict "root" . "component" "frontend") }}
================================================================
*/}}
{{- define "three-tier-app.componentName" -}}
{{- printf "%s-%s" (include "three-tier-app.fullname" .root) .component | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
================================================================
컴포넌트별 레이블
================================================================
*/}}
{{- define "three-tier-app.componentLabels" -}}
{{ include "three-tier-app.labels" .root }}
app.kubernetes.io/component: {{ .component }}
{{- end }}

{{/*
================================================================
컴포넌트별 셀렉터 레이블
================================================================
*/}}
{{- define "three-tier-app.componentSelectorLabels" -}}
{{ include "three-tier-app.selectorLabels" .root }}
app.kubernetes.io/component: {{ .component }}
{{- end }}

{{/*
================================================================
이미지 문자열
사용: {{ include "three-tier-app.image" (dict "image" .Values.frontend.image "global" .Values.global) }}
================================================================
*/}}
{{- define "three-tier-app.image" -}}
{{- $registry := .global.imageRegistry | default "" }}
{{- $repository := .image.repository }}
{{- $tag := .image.tag | default "latest" }}
{{- if $registry }}
{{- printf "%s/%s:%s" $registry $repository $tag }}
{{- else }}
{{- printf "%s:%s" $repository $tag }}
{{- end }}
{{- end }}

{{/*
================================================================
Redis 호스트 이름
================================================================
*/}}
{{- define "three-tier-app.redisHost" -}}
{{- if .Values.redis.enabled }}
{{- printf "%s-redis-master" .Release.Name }}
{{- else }}
{{- .Values.externalRedis.host | default "localhost" }}
{{- end }}
{{- end }}

{{/*
================================================================
보안 컨텍스트 (컨테이너)
================================================================
*/}}
{{- define "three-tier-app.securityContext" -}}
allowPrivilegeEscalation: false
readOnlyRootFilesystem: false
runAsNonRoot: false
{{- end }}

{{/*
================================================================
HTTP Probe
사용: {{ include "three-tier-app.httpProbe" (dict "path" "/health" "port" 80) }}
================================================================
*/}}
{{- define "three-tier-app.httpProbe" -}}
httpGet:
  path: {{ .path | default "/" }}
  port: {{ .port }}
initialDelaySeconds: {{ .initialDelay | default 10 }}
periodSeconds: {{ .period | default 10 }}
timeoutSeconds: {{ .timeout | default 5 }}
failureThreshold: {{ .failures | default 3 }}
{{- end }}
EOF
```

---

## 🔨 실습 5: Frontend 템플릿

### 5-1. Frontend Deployment

```bash
cat > three-tier-app/templates/frontend-deployment.yaml << 'EOF'
{{- if .Values.frontend.enabled }}
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ include "three-tier-app.componentName" (dict "root" . "component" "frontend") }}
  labels:
    {{- include "three-tier-app.componentLabels" (dict "root" . "component" "frontend") | nindent 4 }}
spec:
  replicas: {{ .Values.frontend.replicaCount }}
  selector:
    matchLabels:
      {{- include "three-tier-app.componentSelectorLabels" (dict "root" . "component" "frontend") | nindent 6 }}
  template:
    metadata:
      annotations:
        checksum/config: {{ include (print $.Template.BasePath "/frontend-configmap.yaml") . | sha256sum | trunc 16 }}
        {{- with .Values.podAnnotations }}
        {{- toYaml . | nindent 8 }}
        {{- end }}
      labels:
        {{- include "three-tier-app.componentSelectorLabels" (dict "root" . "component" "frontend") | nindent 8 }}
    spec:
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
      containers:
        - name: {{ .Values.frontend.name }}
          image: {{ include "three-tier-app.image" (dict "image" .Values.frontend.image "global" .Values.global) | quote }}
          imagePullPolicy: {{ .Values.frontend.image.pullPolicy }}
          ports:
            - name: http
              containerPort: 80
              protocol: TCP
          livenessProbe:
            {{- include "three-tier-app.httpProbe" (dict "path" "/" "port" 80 "initialDelay" 5) | nindent 12 }}
          readinessProbe:
            {{- include "three-tier-app.httpProbe" (dict "path" "/" "port" 80 "initialDelay" 3) | nindent 12 }}
          resources:
            {{- toYaml .Values.frontend.resources | nindent 12 }}
          volumeMounts:
            - name: nginx-config
              mountPath: /etc/nginx/nginx.conf
              subPath: nginx.conf
            - name: app-config
              mountPath: /usr/share/nginx/html/config.js
              subPath: config.js
      volumes:
        - name: nginx-config
          configMap:
            name: {{ include "three-tier-app.componentName" (dict "root" . "component" "frontend") }}-config
        - name: app-config
          configMap:
            name: {{ include "three-tier-app.componentName" (dict "root" . "component" "frontend") }}-config
{{- end }}
EOF
```

### 5-2. Frontend Service

```bash
cat > three-tier-app/templates/frontend-service.yaml << 'EOF'
{{- if .Values.frontend.enabled }}
apiVersion: v1
kind: Service
metadata:
  name: {{ include "three-tier-app.componentName" (dict "root" . "component" "frontend") }}
  labels:
    {{- include "three-tier-app.componentLabels" (dict "root" . "component" "frontend") | nindent 4 }}
spec:
  type: {{ .Values.frontend.service.type }}
  ports:
    - port: {{ .Values.frontend.service.port }}
      targetPort: http
      protocol: TCP
      name: http
  selector:
    {{- include "three-tier-app.componentSelectorLabels" (dict "root" . "component" "frontend") | nindent 4 }}
{{- end }}
EOF
```

### 5-3. Frontend ConfigMap

```bash
cat > three-tier-app/templates/frontend-configmap.yaml << 'EOF'
{{- if .Values.frontend.enabled }}
apiVersion: v1
kind: ConfigMap
metadata:
  name: {{ include "three-tier-app.componentName" (dict "root" . "component" "frontend") }}-config
  labels:
    {{- include "three-tier-app.componentLabels" (dict "root" . "component" "frontend") | nindent 4 }}
data:
  nginx.conf: |
    worker_processes {{ .Values.frontend.config.workerProcesses }};
    
    events {
        worker_connections {{ .Values.frontend.config.workerConnections }};
    }
    
    http {
        include       /etc/nginx/mime.types;
        default_type  application/octet-stream;
        
        log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                        '$status $body_bytes_sent "$http_referer" '
                        '"$http_user_agent" "$http_x_forwarded_for"';
        
        access_log /var/log/nginx/access.log main;
        error_log /var/log/nginx/error.log warn;
        
        sendfile on;
        keepalive_timeout 65;
        
        # Gzip
        gzip on;
        gzip_types text/plain text/css application/json application/javascript;
        
        upstream backend {
            server {{ include "three-tier-app.componentName" (dict "root" . "component" "backend") }}:{{ .Values.backend.service.port }};
        }
        
        server {
            listen 80;
            server_name localhost;
            
            root /usr/share/nginx/html;
            index index.html;
            
            # Frontend static files
            location / {
                try_files $uri $uri/ /index.html;
            }
            
            # API proxy
            location /api/ {
                proxy_pass http://backend/;
                proxy_http_version 1.1;
                proxy_set_header Host $host;
                proxy_set_header X-Real-IP $remote_addr;
                proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            }
            
            # Health check
            location /health {
                return 200 'OK';
                add_header Content-Type text/plain;
            }
        }
    }
  
  config.js: |
    window.APP_CONFIG = {
      environment: '{{ .Values.global.environment }}',
      apiUrl: '/api',
      version: '{{ .Chart.AppVersion }}'
    };
{{- end }}
EOF
```

---

## 🔨 실습 6: Backend 템플릿

### 6-1. Backend Deployment

```bash
cat > three-tier-app/templates/backend-deployment.yaml << 'EOF'
{{- if .Values.backend.enabled }}
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ include "three-tier-app.componentName" (dict "root" . "component" "backend") }}
  labels:
    {{- include "three-tier-app.componentLabels" (dict "root" . "component" "backend") | nindent 4 }}
spec:
  replicas: {{ .Values.backend.replicaCount }}
  selector:
    matchLabels:
      {{- include "three-tier-app.componentSelectorLabels" (dict "root" . "component" "backend") | nindent 6 }}
  template:
    metadata:
      {{- with .Values.podAnnotations }}
      annotations:
        {{- toYaml . | nindent 8 }}
      {{- end }}
      labels:
        {{- include "three-tier-app.componentSelectorLabels" (dict "root" . "component" "backend") | nindent 8 }}
    spec:
      {{- with .Values.nodeSelector }}
      nodeSelector:
        {{- toYaml . | nindent 8 }}
      {{- end }}
      containers:
        - name: {{ .Values.backend.name }}
          image: {{ include "three-tier-app.image" (dict "image" .Values.backend.image "global" .Values.global) | quote }}
          imagePullPolicy: {{ .Values.backend.image.pullPolicy }}
          args:
            - "-listen=:{{ .Values.backend.service.port }}"
            - "-text={{ (index .Values.backend.env 1).value }}"
          ports:
            - name: http
              containerPort: {{ .Values.backend.service.port }}
              protocol: TCP
          env:
            {{- range .Values.backend.env }}
            - name: {{ .name }}
              value: {{ .value | quote }}
            {{- end }}
            # Redis 연결 정보
            - name: REDIS_HOST
              value: {{ include "three-tier-app.redisHost" . | quote }}
            - name: REDIS_PORT
              value: "6379"
          livenessProbe:
            {{- include "three-tier-app.httpProbe" (dict "path" "/" "port" (int .Values.backend.service.port) "initialDelay" 10) | nindent 12 }}
          readinessProbe:
            {{- include "three-tier-app.httpProbe" (dict "path" "/" "port" (int .Values.backend.service.port) "initialDelay" 5) | nindent 12 }}
          resources:
            {{- toYaml .Values.backend.resources | nindent 12 }}
{{- end }}
EOF
```

### 6-2. Backend Service

```bash
cat > three-tier-app/templates/backend-service.yaml << 'EOF'
{{- if .Values.backend.enabled }}
apiVersion: v1
kind: Service
metadata:
  name: {{ include "three-tier-app.componentName" (dict "root" . "component" "backend") }}
  labels:
    {{- include "three-tier-app.componentLabels" (dict "root" . "component" "backend") | nindent 4 }}
spec:
  type: {{ .Values.backend.service.type }}
  ports:
    - port: {{ .Values.backend.service.port }}
      targetPort: http
      protocol: TCP
      name: http
  selector:
    {{- include "three-tier-app.componentSelectorLabels" (dict "root" . "component" "backend") | nindent 4 }}
{{- end }}
EOF
```

---

## 🔨 실습 7: Ingress 템플릿

```bash
cat > three-tier-app/templates/ingress.yaml << 'EOF'
{{- if .Values.ingress.enabled }}
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: {{ include "three-tier-app.fullname" . }}
  labels:
    {{- include "three-tier-app.labels" . | nindent 4 }}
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
                {{- if eq .service "frontend" }}
                name: {{ include "three-tier-app.componentName" (dict "root" $ "component" "frontend") }}
                port:
                  number: {{ $.Values.frontend.service.port }}
                {{- else if eq .service "backend" }}
                name: {{ include "three-tier-app.componentName" (dict "root" $ "component" "backend") }}
                port:
                  number: {{ $.Values.backend.service.port }}
                {{- end }}
          {{- end }}
    {{- end }}
{{- end }}
EOF
```

---

## 🔨 실습 8: 테스트 작성

```bash
cat > three-tier-app/templates/tests/test-frontend.yaml << 'EOF'
{{- if .Values.frontend.enabled }}
apiVersion: v1
kind: Pod
metadata:
  name: {{ include "three-tier-app.fullname" . }}-test-frontend
  annotations:
    "helm.sh/hook": test
    "helm.sh/hook-delete-policy": before-hook-creation
spec:
  restartPolicy: Never
  containers:
    - name: test
      image: busybox
      command:
        - sh
        - -c
        - |
          echo "🧪 Testing Frontend..."
          
          # DNS resolution
          nslookup {{ include "three-tier-app.componentName" (dict "root" . "component" "frontend") }}
          
          # HTTP check
          wget -q --spider --timeout=10 \
            http://{{ include "three-tier-app.componentName" (dict "root" . "component" "frontend") }}:{{ .Values.frontend.service.port }}/
          
          if [ $? -eq 0 ]; then
            echo "✅ Frontend test passed!"
            exit 0
          else
            echo "❌ Frontend test failed!"
            exit 1
          fi
{{- end }}
EOF

cat > three-tier-app/templates/tests/test-backend.yaml << 'EOF'
{{- if .Values.backend.enabled }}
apiVersion: v1
kind: Pod
metadata:
  name: {{ include "three-tier-app.fullname" . }}-test-backend
  annotations:
    "helm.sh/hook": test
    "helm.sh/hook-delete-policy": before-hook-creation
spec:
  restartPolicy: Never
  containers:
    - name: test
      image: busybox
      command:
        - sh
        - -c
        - |
          echo "🧪 Testing Backend..."
          
          # HTTP check
          wget -q -O- --timeout=10 \
            http://{{ include "three-tier-app.componentName" (dict "root" . "component" "backend") }}:{{ .Values.backend.service.port }}/
          
          if [ $? -eq 0 ]; then
            echo "✅ Backend test passed!"
            exit 0
          else
            echo "❌ Backend test failed!"
            exit 1
          fi
{{- end }}
EOF

cat > three-tier-app/templates/tests/test-redis.yaml << 'EOF'
{{- if .Values.redis.enabled }}
apiVersion: v1
kind: Pod
metadata:
  name: {{ include "three-tier-app.fullname" . }}-test-redis
  annotations:
    "helm.sh/hook": test
    "helm.sh/hook-delete-policy": before-hook-creation
spec:
  restartPolicy: Never
  containers:
    - name: test
      image: busybox
      command:
        - sh
        - -c
        - |
          echo "🧪 Testing Redis..."
          
          # TCP check on Redis port
          nc -z {{ include "three-tier-app.redisHost" . }} 6379
          
          if [ $? -eq 0 ]; then
            echo "✅ Redis test passed!"
            exit 0
          else
            echo "❌ Redis test failed!"
            exit 1
          fi
{{- end }}
EOF
```

---

## 🔨 실습 9: NOTES.txt

```bash
cat > three-tier-app/templates/NOTES.txt << 'EOF'
🎉 {{ include "three-tier-app.fullname" . }} 배포 완료!

==================================================
📋 릴리스 정보
==================================================
  릴리스 이름:  {{ .Release.Name }}
  네임스페이스: {{ .Release.Namespace }}
  환경:        {{ .Values.global.environment }}
  Chart:       {{ include "three-tier-app.chart" . }}

==================================================
📦 배포된 컴포넌트
==================================================
{{- if .Values.frontend.enabled }}
  ✅ Frontend: {{ include "three-tier-app.componentName" (dict "root" . "component" "frontend") }}
{{- end }}
{{- if .Values.backend.enabled }}
  ✅ Backend:  {{ include "three-tier-app.componentName" (dict "root" . "component" "backend") }}
{{- end }}
{{- if .Values.redis.enabled }}
  ✅ Redis:    {{ include "three-tier-app.redisHost" . }}
{{- end }}

==================================================
🌐 접속 방법
==================================================
{{- if .Values.ingress.enabled }}
Ingress가 활성화되어 있습니다:
{{- range .Values.ingress.hosts }}
  http://{{ .host }}
{{- end }}

hosts 파일에 다음을 추가하세요:
  127.0.0.1 {{ (index .Values.ingress.hosts 0).host }}

{{- else }}

Port-forward로 접속:

# Frontend
kubectl port-forward svc/{{ include "three-tier-app.componentName" (dict "root" . "component" "frontend") }} 8080:{{ .Values.frontend.service.port }} -n {{ .Release.Namespace }}

# Backend (직접 접속)
kubectl port-forward svc/{{ include "three-tier-app.componentName" (dict "root" . "component" "backend") }} 3000:{{ .Values.backend.service.port }} -n {{ .Release.Namespace }}

접속 URL:
  Frontend: http://localhost:8080
  Backend:  http://localhost:3000
  API via Frontend: http://localhost:8080/api/

{{- end }}

==================================================
🧪 테스트
==================================================
  helm test {{ .Release.Name }} -n {{ .Release.Namespace }}

==================================================
📊 상태 확인
==================================================
  kubectl get all -n {{ .Release.Namespace }} -l app.kubernetes.io/instance={{ .Release.Name }}
EOF
```

---

## 🔨 실습 10: 환경별 Values 파일

### 10-1. Development

```bash
cat > three-tier-app/values-dev.yaml << 'EOF'
global:
  environment: development

frontend:
  replicaCount: 1
  resources:
    requests:
      cpu: 50m
      memory: 64Mi

backend:
  replicaCount: 1
  env:
    - name: PORT
      value: "3000"
    - name: MESSAGE
      value: "Hello from DEV Backend!"

redis:
  enabled: true
EOF
```

### 10-2. Production

```bash
cat > three-tier-app/values-prod.yaml << 'EOF'
global:
  environment: production

frontend:
  replicaCount: 3
  resources:
    requests:
      cpu: 200m
      memory: 256Mi
    limits:
      cpu: 500m
      memory: 512Mi

backend:
  replicaCount: 3
  env:
    - name: PORT
      value: "3000"
    - name: MESSAGE
      value: "Hello from PRODUCTION Backend!"
  resources:
    requests:
      cpu: 500m
      memory: 512Mi
    limits:
      cpu: 1000m
      memory: 1Gi

redis:
  enabled: true
  architecture: replication
  replica:
    replicaCount: 2

ingress:
  enabled: true
  className: nginx
  annotations:
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
  hosts:
    - host: myapp.example.com
      paths:
        - path: /
          pathType: Prefix
          service: frontend
        - path: /api
          pathType: Prefix
          service: backend
  tls:
    - secretName: myapp-tls
      hosts:
        - myapp.example.com
EOF
```

---

## 🔨 실습 11: 배포 및 테스트

### 11-1. 의존성 설치

```bash
cd three-tier-app
helm dependency update
cd ..
```

### 11-2. Chart 검증

```bash
helm lint three-tier-app
helm lint three-tier-app -f three-tier-app/values-prod.yaml
```

### 11-3. 템플릿 미리보기

```bash
# Development
helm template myapp three-tier-app -f three-tier-app/values-dev.yaml | head -100

# Production
helm template myapp three-tier-app -f three-tier-app/values-prod.yaml | head -100
```

### 11-4. 배포

```bash
kubectl create namespace final-project

# Development 환경 배포
helm install myapp three-tier-app \
  --namespace final-project \
  -f three-tier-app/values-dev.yaml
```

### 11-5. 확인

```bash
# 리소스 확인
kubectl get all -n final-project

# Pod 상태
kubectl get pods -n final-project -w

# 로그 확인
kubectl logs -l app.kubernetes.io/component=frontend -n final-project
kubectl logs -l app.kubernetes.io/component=backend -n final-project
```

### 11-6. 테스트 실행

```bash
helm test myapp -n final-project
```

### 11-7. 접속 테스트

```bash
# Frontend port-forward
kubectl port-forward svc/myapp-three-tier-app-frontend 8080:80 -n final-project &

# Backend port-forward  
kubectl port-forward svc/myapp-three-tier-app-backend 3000:3000 -n final-project &

# 테스트
curl http://localhost:8080/health
curl http://localhost:3000
curl http://localhost:8080/api/

# Port-forward 종료
pkill -f "port-forward"
```

---

## 🔨 실습 12: 업그레이드 시뮬레이션

```bash
# Production으로 업그레이드
helm upgrade myapp three-tier-app \
  --namespace final-project \
  -f three-tier-app/values-prod.yaml \
  --set ingress.enabled=false  # Kind에서는 ingress 비활성화

# 변경사항 확인
kubectl get pods -n final-project
helm history myapp -n final-project
```

---

## ✅ 최종 체크리스트

- [ ] 3-tier 아키텍처 Chart를 설계할 수 있다
- [ ] 공통 Helper 함수를 작성하고 활용할 수 있다
- [ ] 환경별 values 파일을 분리할 수 있다
- [ ] 의존성(Redis)을 추가하고 설정할 수 있다
- [ ] Ingress를 조건부로 생성할 수 있다
- [ ] 통합 테스트를 작성할 수 있다
- [ ] 운영 환경 수준의 Chart를 작성할 수 있다

---

## 🧹 정리

```bash
helm uninstall myapp -n final-project
kubectl delete namespace final-project
```

---

## 🎓 학습 완료!

축하합니다! Helm 마스터 과정을 완료했습니다.

### 다음 단계 추천

1. **Helm 공식 문서**: https://helm.sh/docs/
2. **Artifact Hub**: https://artifacthub.io/ (공개 Charts 탐색)
3. **Helm Charts 모범 사례**: https://helm.sh/docs/chart_best_practices/
4. **실제 프로젝트에 적용**: 자신의 애플리케이션을 Chart로 만들어보세요!

### Kind 클러스터 삭제

```bash
kind delete cluster --name helm-lab
```
