# 09. 테스트와 디버깅

## 🎯 학습 목표

- Chart 개발 시 디버깅 기법을 익힌다
- `helm lint`, `helm template`을 활용한다
- 테스트 작성 및 실행 방법을 배운다
- 일반적인 오류와 해결 방법을 파악한다

---

## 🔨 실습 준비

```bash
cd 09-testing-debugging

mkdir -p debuglab/templates/tests

cat > debuglab/Chart.yaml << 'EOF'
apiVersion: v2
name: debuglab
description: Testing and debugging lab
version: 0.1.0
appVersion: "1.0.0"
EOF

cat > debuglab/values.yaml << 'EOF'
app:
  name: debugapp
  environment: development

image:
  repository: nginx
  tag: "1.24"

replicaCount: 1

service:
  enabled: true
  type: ClusterIP
  port: 80

resources:
  requests:
    cpu: 100m
    memory: 128Mi

config:
  key1: value1
  key2: value2
EOF
```

---

## 🔨 실습 1: helm lint - 문법 검사

### 1-1. 정상 Chart 검사

```bash
cat > debuglab/templates/deployment.yaml << 'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}-app
spec:
  replicas: {{ .Values.replicaCount }}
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
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
          ports:
            - containerPort: 80
EOF

helm lint debuglab
```

### 1-2. 문제가 있는 Chart

```bash
# 의도적으로 오류 추가
cat > debuglab/templates/broken.yaml << 'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: {{ .Release.Name }}-config
data:
  # 존재하지 않는 값 참조
  broken: {{ .Values.nonexistent.value }}
EOF

helm lint debuglab
# 에러 발생!

# 파일 삭제
rm debuglab/templates/broken.yaml
```

### 1-3. strict 모드

```bash
# 경고도 에러로 처리
helm lint debuglab --strict
```

---

## 🔨 실습 2: helm template - 렌더링 미리보기

### 2-1. 전체 렌더링

```bash
helm template myrelease debuglab
```

### 2-2. 특정 파일만 렌더링

```bash
helm template myrelease debuglab -s templates/deployment.yaml
```

### 2-3. 다양한 values로 테스트

```bash
# CLI values
helm template myrelease debuglab --set replicaCount=3

# 파일 values
cat > test-values.yaml << 'EOF'
replicaCount: 5
image:
  tag: "latest"
EOF

helm template myrelease debuglab -f test-values.yaml
```

### 2-4. 네임스페이스 및 릴리스 정보 포함

```bash
helm template myrelease debuglab \
  --namespace production \
  --set app.environment=production
```

---

## 🔨 실습 3: --debug와 --dry-run

### 3-1. dry-run 설치

```bash
kubectl create namespace lab09

# 실제 설치 없이 시뮬레이션
helm install myrelease debuglab \
  --namespace lab09 \
  --dry-run
```

### 3-2. debug 모드

```bash
# 상세 디버그 정보
helm install myrelease debuglab \
  --namespace lab09 \
  --dry-run \
  --debug
```

### 3-3. 실제 설치와 비교

```bash
# 실제 설치
helm install myrelease debuglab --namespace lab09

# 상태 확인
helm status myrelease --namespace lab09
```

---

## 🔨 실습 4: 템플릿 디버깅 기법

### 4-1. 주석으로 값 확인

```bash
cat > debuglab/templates/debug-configmap.yaml << 'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: {{ .Release.Name }}-debug
data:
  # 디버깅: 값 확인용
  debug_info: |
    Release Name: {{ .Release.Name }}
    Release Namespace: {{ .Release.Namespace }}
    Chart Name: {{ .Chart.Name }}
    Chart Version: {{ .Chart.Version }}
    Values dump:
{{ .Values | toYaml | indent 4 }}
EOF

helm template myrelease debuglab -s templates/debug-configmap.yaml
```

### 4-2. printf로 디버깅

```bash
cat > debuglab/templates/printf-debug.yaml << 'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: {{ .Release.Name }}-printf-debug
data:
  {{- $fullName := printf "%s-%s" .Release.Name .Values.app.name }}
  # printf 결과: {{ $fullName }}
  full_name: {{ $fullName | quote }}
  
  {{- $envType := eq .Values.app.environment "production" | ternary "prod" "non-prod" }}
  # 환경 타입: {{ $envType }}
  env_type: {{ $envType | quote }}
EOF

helm template myrelease debuglab -s templates/printf-debug.yaml
```

### 4-3. fail 함수로 유효성 검사

```bash
cat > debuglab/templates/validation.yaml << 'EOF'
{{- if not .Values.app.name }}
{{- fail "app.name is required!" }}
{{- end }}

{{- if and (eq .Values.app.environment "production") (lt (int .Values.replicaCount) 2) }}
{{- fail "Production environment requires at least 2 replicas!" }}
{{- end }}

apiVersion: v1
kind: ConfigMap
metadata:
  name: {{ .Release.Name }}-validated
data:
  message: "Validation passed!"
EOF
```

```bash
# 정상
helm template myrelease debuglab -s templates/validation.yaml

# 실패 케이스 1: app.name 누락
helm template myrelease debuglab -s templates/validation.yaml --set app.name=null
# Error!

# 실패 케이스 2: production인데 replica 1
helm template myrelease debuglab -s templates/validation.yaml \
  --set app.environment=production \
  --set replicaCount=1
# Error!
```

---

## 🔨 실습 5: 런타임 디버깅

### 5-1. 설치된 릴리스 정보 확인

```bash
# 릴리스 목록
helm list --namespace lab09

# 릴리스 상태
helm status myrelease --namespace lab09

# 릴리스 히스토리
helm history myrelease --namespace lab09
```

### 5-2. 실제 배포된 manifest 확인

```bash
# 렌더링된 manifest
helm get manifest myrelease --namespace lab09

# 적용된 values
helm get values myrelease --namespace lab09

# 모든 정보
helm get all myrelease --namespace lab09
```

### 5-3. Kubernetes 리소스와 비교

```bash
# Helm이 알고 있는 것
helm get manifest myrelease -n lab09 | grep "kind:"

# 실제 Kubernetes 리소스
kubectl get all -n lab09

# 특정 리소스 상세
kubectl describe deployment myrelease-app -n lab09
```

---

## 🔨 실습 6: Chart 테스트 작성

### 6-1. 기본 연결 테스트

```bash
cat > debuglab/templates/service.yaml << 'EOF'
{{- if .Values.service.enabled }}
apiVersion: v1
kind: Service
metadata:
  name: {{ .Release.Name }}-app
spec:
  type: {{ .Values.service.type }}
  ports:
    - port: {{ .Values.service.port }}
      targetPort: 80
  selector:
    app: {{ .Values.app.name }}
{{- end }}
EOF

cat > debuglab/templates/tests/test-connection.yaml << 'EOF'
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
    - name: test
      image: busybox
      command:
        - sh
        - -c
        - |
          echo "Testing connection to {{ .Release.Name }}-app..."
          
          # DNS 해석 테스트
          nslookup {{ .Release.Name }}-app
          
          # HTTP 연결 테스트
          wget -q --spider --timeout=5 http://{{ .Release.Name }}-app:{{ .Values.service.port }}
          
          if [ $? -eq 0 ]; then
            echo "✅ Connection test passed!"
            exit 0
          else
            echo "❌ Connection test failed!"
            exit 1
          fi
EOF
```

### 6-2. 설정 테스트

```bash
cat > debuglab/templates/tests/test-config.yaml << 'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: {{ .Release.Name }}-test-config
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
          echo "Testing configuration..."
          
          # 환경 검증
          if [ "{{ .Values.app.environment }}" = "production" ]; then
            if [ {{ .Values.replicaCount }} -lt 2 ]; then
              echo "❌ Production should have at least 2 replicas!"
              exit 1
            fi
          fi
          
          # 리소스 설정 확인
          if [ -z "{{ .Values.resources.requests.cpu }}" ]; then
            echo "❌ CPU request is not set!"
            exit 1
          fi
          
          echo "✅ Configuration test passed!"
          exit 0
EOF
```

### 6-3. 테스트 실행

```bash
helm upgrade myrelease debuglab --namespace lab09

# 모든 테스트 실행
helm test myrelease --namespace lab09

# 테스트 결과 확인
kubectl get pods -n lab09 | grep test

# 테스트 로그
kubectl logs myrelease-test-connection -n lab09
kubectl logs myrelease-test-config -n lab09
```

---

## 🔨 실습 7: 일반적인 오류와 해결

### 7-1. YAML 문법 오류

```bash
# 오류 예시
cat > debuglab/templates/yaml-error.yaml << 'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: yaml-error
data:
  key1: value1
   key2: value2  # 잘못된 들여쓰기!
EOF

helm lint debuglab
# Error 발생

rm debuglab/templates/yaml-error.yaml
```

### 7-2. 템플릿 오류 - 존재하지 않는 값

```bash
cat > debuglab/templates/nil-error.yaml << 'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: nil-error
data:
  # 안전하지 않은 접근
  # unsafe: {{ .Values.missing.nested.value }}
  
  # 안전한 접근 방법들:
  # 방법 1: default
  safe1: {{ .Values.missing | default "default-value" }}
  
  # 방법 2: if 체크
  {{- if .Values.missing }}
  safe2: {{ .Values.missing }}
  {{- else }}
  safe2: "default-value"
  {{- end }}
  
  # 방법 3: with
  {{- with .Values.missing }}
  safe3: {{ . }}
  {{- else }}
  safe3: "default-value"
  {{- end }}
EOF

helm template test debuglab -s templates/nil-error.yaml
rm debuglab/templates/nil-error.yaml
```

### 7-3. 타입 오류

```bash
cat > debuglab/templates/type-error.yaml << 'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: type-demo
data:
  # 숫자를 문자열로 (YAML에서 필요시)
  port_string: {{ .Values.service.port | quote }}
  
  # 문자열을 숫자로
  # replica_count: {{ "3" | int }}
  
  # Boolean 처리
  is_enabled: {{ .Values.service.enabled | toString | quote }}
EOF

helm template test debuglab -s templates/type-error.yaml
rm debuglab/templates/type-error.yaml
```

### 7-4. 공백/들여쓰기 문제

```bash
cat > debuglab/templates/whitespace-debug.yaml << 'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: whitespace-demo
  labels:
    # 올바른 패턴
    {{- range $key, $value := .Values.config }}
    {{ $key }}: {{ $value | quote }}
    {{- end }}
data:
  # nindent vs indent
  # nindent: 새 줄 + 들여쓰기
  config_nindent: |
{{- .Values.config | toYaml | nindent 4 }}
  # indent: 첫 줄 제외 들여쓰기
  config_indent: |
{{ .Values.config | toYaml | indent 4 }}
EOF

helm template test debuglab -s templates/whitespace-debug.yaml
rm debuglab/templates/whitespace-debug.yaml
```

---

## 📖 디버깅 체크리스트

문제 발생 시 순서대로 확인:

1. **`helm lint`**: 기본 문법 검사
2. **`helm template`**: 렌더링 결과 확인
3. **`helm install --dry-run --debug`**: 전체 시뮬레이션
4. **`kubectl describe`**: Kubernetes 레벨 오류
5. **`kubectl logs`**: 컨테이너 로그
6. **`helm get manifest`**: 실제 배포된 manifest

---

## 📖 유용한 디버깅 명령어

```bash
# Chart 검증
helm lint <chart>
helm lint <chart> --strict

# 템플릿 렌더링
helm template <name> <chart>
helm template <name> <chart> -s templates/<file>
helm template <name> <chart> --debug

# 설치 시뮬레이션
helm install <name> <chart> --dry-run
helm install <name> <chart> --dry-run --debug

# 릴리스 정보
helm status <release>
helm history <release>
helm get manifest <release>
helm get values <release>
helm get all <release>

# 테스트
helm test <release>
helm test <release> --logs
```

---

## ✅ 체크리스트

- [ ] `helm lint`로 Chart를 검증할 수 있다
- [ ] `helm template`로 렌더링 결과를 확인할 수 있다
- [ ] `--dry-run --debug`로 설치를 시뮬레이션할 수 있다
- [ ] Chart 테스트를 작성하고 실행할 수 있다
- [ ] 일반적인 템플릿 오류를 해결할 수 있다

---

## 🧹 정리

```bash
helm uninstall myrelease -n lab09
kubectl delete namespace lab09
rm -rf debuglab test-values.yaml
```

---

## ➡️ 다음 단계

[10. 실전 프로젝트 - 3-tier 앱 배포](../10-final-project/README.md)
