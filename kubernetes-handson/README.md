# Kubernetes Hands-on Tutorial

Learn Kubernetes using kind (Kubernetes in Docker).

## Prerequisites

- Docker
- kind: `brew install kind`
- kubectl: `brew install kubectl`

## What You'll Learn

1. **01-kind-setup**: Create local Kubernetes cluster
2. **02-pods-deployments**: Pods, Deployments, ReplicaSets
3. **03-services-ingress**: Services, Ingress, load balancing
4. **04-configmaps-secrets**: Configuration management

## Quick Start

```bash
cd 01-kind-setup
./setup.sh  # Creates kind cluster
kubectl get nodes  # Verify cluster
```

## Why kind?

- Runs Kubernetes in Docker containers
- Perfect for local development and testing
- Multi-node clusters on a single machine
- Fast to create and destroy
