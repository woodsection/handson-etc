# Step 04: ConfigMaps and Secrets

## Goal
Manage configuration and sensitive data.

## Concepts

### ConfigMap
Non-sensitive configuration data (env vars, config files).

### Secret
Sensitive data (passwords, tokens, keys).
Base64 encoded (NOT encrypted by default!).

## Run Examples

```bash
# Create ConfigMap
kubectl apply -f configmap.yaml
kubectl get configmap
kubectl describe configmap app-config

# Create Secret
kubectl apply -f secret.yaml
kubectl get secret
kubectl describe secret app-secret
# View secret value (base64 decoded)
kubectl get secret app-secret -o jsonpath='{.data.password}' | base64 -d

# Deploy app using ConfigMap and Secret
kubectl apply -f deployment.yaml
kubectl get pods
kubectl exec -it <pod-name> -- env | grep APP_

# Clean up
kubectl delete -f .
```

## Creating Secrets from CLI

```bash
# From literal
kubectl create secret generic my-secret \
  --from-literal=username=admin \
  --from-literal=password=secret123

# From file
kubectl create secret generic tls-secret \
  --from-file=tls.crt=./cert.pem \
  --from-file=tls.key=./key.pem

# Docker registry credentials
kubectl create secret docker-registry regcred \
  --docker-server=registry.example.com \
  --docker-username=user \
  --docker-password=pass
```

## Files

- `configmap.yaml` - ConfigMap definition
- `secret.yaml` - Secret definition
- `deployment.yaml` - App using ConfigMap and Secret
