# Step 01: Kind Setup

## Create Cluster

```bash
# Create a simple cluster
kind create cluster --name handson

# Or with config for multi-node
kind create cluster --config kind-config.yaml --name handson

# Verify
kubectl cluster-info
kubectl get nodes
```

## Delete Cluster

```bash
kind delete cluster --name handson
```
