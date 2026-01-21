# 02. Chart 구조 이해 - 직접 만들어보기

## 🎯 학습 목표

- Helm Chart의 디렉토리 구조를 이해한다
- `helm create`로 Chart를 생성한다
- 각 파일의 역할을 파악한다
- 첫 번째 Chart를 직접 만들어 배포한다

---

## 📖 Chart 구조 개요

```
my-chart/
├── Chart.yaml          # Chart 메타데이터 (필수)
├── values.yaml         # 기본 설정값 (필수)
├── charts/             # 의존 Chart들
├── templates/          # 템플릿 파일들
│   ├── NOTES.txt       # 설치 후 출력되는 메시지
│   ├── _helpers.tpl    # 재사용 템플릿 정의
│   ├── deployment.yaml
│   ├── service.yaml
│   └── ...
└── .helmignore         # 패키징 시 제외할 파일
```

---

## 🔨 실습 1: helm create로 Chart 생성

### 1-1. 기본 Chart 생성

```bash
cd 02-chart-structure

# Chart 생성
helm create hello-chart

# 구조 확인
tree hello-chart
# tree가 없다면: ls -la hello-chart/**/*
```

### 1-2. 생성된 파일 살펴보기

```bash
# Chart.yaml - 메타데이터
cat hello-chart/Chart.yaml

# values.yaml - 기본 설정
cat hello-chart/values.yaml

# templates 디렉토리
ls hello-chart/templates/
```

---

## 🔨 실습 2: Chart.yaml 이해하기

```bash
cat hello-chart/Chart.yaml
```

```yaml
apiVersion: v2              # Helm 3는 v2
name: hello-chart           # Chart 이름
description: A Helm chart   # 설명
type: application           # application 또는 library
version: 0.1.0              # Chart 버전 (SemVer)
appVersion: "1.16.0"        # 앱 버전
```

### 버전 규칙

- **version**: Chart 자체의 버전 (Chart 변경 시 올림)
- **appVersion**: Chart가 배포하는 앱의 버전 (nginx 1.16.0 등)

---

## 🔨 실습 3: 간단한 Chart 직접 만들기

기본 생성된 Chart를 지우고, 처음부터 만들어봅시다.

### 3-1. 기존 Chart 삭제 및 새로 시작

```bash
rm -rf hello-chart

# 최소 구조 생성
mkdir -p hello-chart/templates
```

### 3-2. Chart.yaml 작성

```bash
cat > hello-chart/Chart.yaml << 'EOF'
apiVersion: v2
name: hello-chart
description: My first Helm chart
version: 0.1.0
appVersion: "1.0.0"
EOF
```

### 3-3. values.yaml 작성

```bash
cat > hello-chart/values.yaml << 'EOF'
# 이미지 설정
image:
  repository: nginx
  tag: "1.24"
  pullPolicy: IfNotPresent

# 레플리카 수
replicaCount: 1

# 서비스 설정
service:
  type: ClusterIP
  port: 80
EOF
```

### 3-4. Deployment 템플릿 작성

```bash
cat > hello-chart/templates/deployment.yaml << 'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}-hello
  labels:
    app: {{ .Release.Name }}-hello
spec:
  replicas: {{ .Values.replicaCount }}
  selector:
    matchLabels:
      app: {{ .Release.Name }}-hello
  template:
    metadata:
      labels:
        app: {{ .Release.Name }}-hello
    spec:
      containers:
        - name: hello
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
          imagePullPolicy: {{ .Values.image.pullPolicy }}
          ports:
            - containerPort: 80
EOF
```

### 3-5. Service 템플릿 작성

```bash
cat > hello-chart/templates/service.yaml << 'EOF'
apiVersion: v1
kind: Service
metadata:
  name: {{ .Release.Name }}-hello
spec:
  type: {{ .Values.service.type }}
  selector:
    app: {{ .Release.Name }}-hello
  ports:
    - port: {{ .Values.service.port }}
      targetPort: 80
EOF
```

### 3-6. NOTES.txt 작성 (설치 후 메시지)

```bash
cat > hello-chart/templates/NOTES.txt << 'EOF'
🎉 {{ .Release.Name }} 배포 완료!

다음 명령어로 서비스에 접근하세요:

  kubectl port-forward svc/{{ .Release.Name }}-hello {{ .Values.service.port }}:{{ .Values.service.port }} -n {{ .Release.Namespace }}

그 후 브라우저에서 http://localhost:{{ .Values.service.port }} 접속
EOF
```

---

## 🔨 실습 4: Chart 검증 및 배포

### 4-1. Chart 문법 검증

```bash
helm lint hello-chart
```

### 4-2. 템플릿 렌더링 미리보기

```bash
helm template my-release hello-chart
```

### 4-3. 실제 배포

```bash
# 네임스페이스 생성
kubectl create namespace lab02

# Chart 설치
helm install my-hello hello-chart --namespace lab02

# 확인
helm list -n lab02
kubectl get all -n lab02
```

### 4-4. 접속 테스트

```bash
# Port-forward
kubectl port-forward svc/my-hello-hello 8080:80 -n lab02 &

# 테스트 (다른 터미널에서)
curl http://localhost:8080

# Port-forward 종료
pkill -f "port-forward"
```

---

## 🔨 실습 5: Values로 설정 변경

### 5-1. custom-values.yaml 작성

```bash
cat > custom-values.yaml << 'EOF'
replicaCount: 3

image:
  repository: httpd
  tag: "2.4"

service:
  port: 8080
EOF
```

### 5-2. 업그레이드

```bash
helm upgrade my-hello hello-chart \
  --namespace lab02 \
  -f custom-values.yaml
```

### 5-3. 변경 확인

```bash
kubectl get pods -n lab02
kubectl get svc -n lab02
```

---

## 📖 템플릿에서 사용하는 내장 객체

| 객체 | 설명 | 예시 |
|------|------|------|
| `.Release.Name` | Release 이름 | my-hello |
| `.Release.Namespace` | 네임스페이스 | lab02 |
| `.Release.IsInstall` | 설치 여부 | true/false |
| `.Release.IsUpgrade` | 업그레이드 여부 | true/false |
| `.Chart.Name` | Chart 이름 | hello-chart |
| `.Chart.Version` | Chart 버전 | 0.1.0 |
| `.Values.*` | values.yaml의 값들 | .Values.image.tag |

---

## 🔨 실습 6: 구조 확인

최종 Chart 구조를 확인합니다.

```bash
tree hello-chart
```

```
hello-chart/
├── Chart.yaml           # 메타데이터
├── values.yaml          # 기본 설정
└── templates/
    ├── NOTES.txt        # 설치 후 메시지
    ├── deployment.yaml  # Deployment 템플릿
    └── service.yaml     # Service 템플릿
```

---

## ✅ 체크리스트

- [ ] Chart의 기본 구조를 이해했다
- [ ] Chart.yaml의 역할을 안다
- [ ] values.yaml이 어떻게 사용되는지 안다
- [ ] 템플릿에서 {{ .Values.xxx }} 문법을 이해했다
- [ ] 직접 만든 Chart를 배포할 수 있다

---

## 🧹 정리

```bash
helm uninstall my-hello -n lab02
kubectl delete namespace lab02
rm -f custom-values.yaml
```

---

## ➡️ 다음 단계

[03. Values와 템플릿 - 동적 설정](../03-values-and-templates/README.md)
