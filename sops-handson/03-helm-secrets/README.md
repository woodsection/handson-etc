# Step 03: SOPS with Helm Secrets

## Goal
Use SOPS encrypted secrets with Helm charts.

## Install helm-secrets Plugin

```bash
helm plugin install https://github.com/jkroepke/helm-secrets
```

## Structure

```
my-chart/
├── Chart.yaml
├── values.yaml          # Non-sensitive values
├── secrets.yaml         # SOPS encrypted secrets
└── templates/
    └── secret.yaml
```

## Encrypt Secrets

```bash
# Create secrets file
cat > secrets.yaml << EOF
db:
  password: supersecret
api:
  key: sk_live_xxx
EOF

# Encrypt
sops -e -i secrets.yaml
```

## Use with Helm

```bash
# Install with encrypted secrets
helm secrets install myapp ./my-chart -f secrets.yaml

# Upgrade
helm secrets upgrade myapp ./my-chart -f secrets.yaml

# Template (see rendered output)
helm secrets template myapp ./my-chart -f secrets.yaml
```

## Files

- `example-chart/` - Example Helm chart with secrets
