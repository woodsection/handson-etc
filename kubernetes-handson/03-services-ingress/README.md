# Step 03: Services and Ingress

## Goal
Expose applications using Services and Ingress.

## Concepts

### Service Types

| Type | Use Case |
|------|----------|
| ClusterIP | Internal only (default) |
| NodePort | Expose on node's IP |
| LoadBalancer | External load balancer |

### Ingress
HTTP/HTTPS routing with host/path rules.

## Run Examples

```bash
# Deploy application
kubectl apply -f deployment.yaml

# Create ClusterIP service
kubectl apply -f service-clusterip.yaml
kubectl get svc

# Test internal access
kubectl run test --rm -it --image=busybox -- wget -qO- http://nginx-service

# Create NodePort service
kubectl apply -f service-nodeport.yaml
# Access via: http://localhost:30080

# Install NGINX Ingress Controller (for kind)
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/main/deploy/static/provider/kind/deploy.yaml
kubectl wait --namespace ingress-nginx \
  --for=condition=ready pod \
  --selector=app.kubernetes.io/component=controller \
  --timeout=90s

# Create Ingress
kubectl apply -f ingress.yaml
# Access via: http://localhost/

# Clean up
kubectl delete -f .
```

## Files

- `deployment.yaml` - Application deployment
- `service-clusterip.yaml` - ClusterIP service
- `service-nodeport.yaml` - NodePort service
- `ingress.yaml` - Ingress rules
