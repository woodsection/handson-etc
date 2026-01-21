# ArgoCD Hands-on Tutorial

Learn ArgoCD - GitOps continuous delivery for Kubernetes.

## Prerequisites

- kind cluster running (see kubernetes-handson)
- kubectl
- argocd CLI: `brew install argocd`

## What You'll Learn

1. **01-setup**: Install ArgoCD in Kubernetes
2. **02-apps**: Create your first ArgoCD Application
3. **03-app-of-apps**: Manage multiple apps with App-of-Apps pattern
4. **04-sync-strategies**: Auto-sync, manual sync, sync waves

## Quick Start

```bash
cd 01-setup
./install.sh  # Installs ArgoCD
kubectl port-forward svc/argocd-server -n argocd 8080:443
# Open https://localhost:8080
```

## GitOps Workflow

1. Define desired state in Git (Kubernetes manifests)
2. ArgoCD watches the Git repo
3. Detects drift between Git and cluster
4. Syncs cluster to match Git
