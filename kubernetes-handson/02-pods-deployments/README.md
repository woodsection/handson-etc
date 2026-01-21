# Step 02: Pods and Deployments

## Goal
Understand Pods, Deployments, and ReplicaSets.

## Concepts

### Pod
The smallest deployable unit in Kubernetes. Contains one or more containers.

### Deployment
Manages Pod lifecycle - ensures desired replicas are running.

### ReplicaSet
Created by Deployment, maintains pod replicas.

```
Deployment
    └── ReplicaSet
            └── Pod
            └── Pod
            └── Pod
```

## Run Examples

```bash
# Apply a simple pod
kubectl apply -f pod.yaml
kubectl get pods
kubectl describe pod nginx-pod

# Apply a deployment
kubectl apply -f deployment.yaml
kubectl get deployments
kubectl get pods
kubectl get replicasets

# Scale deployment
kubectl scale deployment nginx-deployment --replicas=5
kubectl get pods -w  # Watch pods scale

# Update image (triggers rolling update)
kubectl set image deployment/nginx-deployment nginx=nginx:1.25
kubectl rollout status deployment/nginx-deployment

# Rollback
kubectl rollout undo deployment/nginx-deployment

# Clean up
kubectl delete -f deployment.yaml
kubectl delete -f pod.yaml
```

## Files

- `pod.yaml` - Simple Pod definition
- `deployment.yaml` - Deployment with 3 replicas
