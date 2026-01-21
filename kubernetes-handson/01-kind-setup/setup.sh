#!/bin/bash
set -e

CLUSTER_NAME="handson"

echo "Creating kind cluster: $CLUSTER_NAME"

# Check if cluster exists
if kind get clusters | grep -q "^${CLUSTER_NAME}$"; then
    echo "Cluster '$CLUSTER_NAME' already exists."
    echo "Delete with: kind delete cluster --name $CLUSTER_NAME"
    exit 0
fi

# Create cluster with config
kind create cluster --config kind-config.yaml --name $CLUSTER_NAME

echo ""
echo "Cluster created! Verify with:"
echo "  kubectl cluster-info"
echo "  kubectl get nodes"
echo ""
echo "To delete: kind delete cluster --name $CLUSTER_NAME"
