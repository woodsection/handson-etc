# Step 02: ArgoCD Applications

## Goal
Create your first ArgoCD Application to deploy from Git.

## Concepts

### Application CRD
ArgoCD uses a custom resource to define what to deploy:
- **Source**: Git repository and path
- **Destination**: Kubernetes cluster and namespace
- **Sync Policy**: Auto or manual sync

## Create an Application

### Via CLI

```bash
argocd app create nginx-app \
  --repo https://github.com/argoproj/argocd-example-apps.git \
  --path guestbook \
  --dest-server https://kubernetes.default.svc \
  --dest-namespace default

# Sync the app
argocd app sync nginx-app
```

### Via YAML

```bash
kubectl apply -f application.yaml
```

## Check Application Status

```bash
# List apps
argocd app list

# Get app details
argocd app get nginx-app

# See diff between Git and cluster
argocd app diff nginx-app

# Sync app
argocd app sync nginx-app

# In UI: http://localhost:8080
```

## Files

- `application.yaml` - Application manifest
- `application-auto-sync.yaml` - Auto-sync application
