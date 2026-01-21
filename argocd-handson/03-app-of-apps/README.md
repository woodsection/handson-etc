# Step 03: App of Apps Pattern

## Goal
Manage multiple applications with a single parent Application.

## The Pattern

Instead of creating each Application manually, create one "root" Application
that manages other Applications.

```
root-app (Application)
    └── apps/
        ├── frontend.yaml  (Application)
        ├── backend.yaml   (Application)
        └── database.yaml  (Application)
```

## Structure

```
my-gitops-repo/
├── apps/                    # App of Apps definitions
│   ├── frontend.yaml
│   ├── backend.yaml
│   └── monitoring.yaml
├── manifests/               # Actual K8s manifests
│   ├── frontend/
│   ├── backend/
│   └── monitoring/
└── root-app.yaml           # The parent Application
```

## Deploy

```bash
# Deploy the root app
kubectl apply -f root-app.yaml

# ArgoCD will automatically create child Applications
argocd app list
```

## Files

- `root-app.yaml` - Parent application
- `apps/` - Directory with child Application definitions
