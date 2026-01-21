# Step 02: Encrypt and Decrypt

## Goal
Encrypt secrets with SOPS and decrypt them when needed.

## Prerequisites

Generate age keys first (see `01-age-keys`).

## Create .sops.yaml Config

```yaml
# .sops.yaml in your project root
creation_rules:
  - age: >-
      age1yourpublickeyhere...
```

## Encrypt a File

```bash
# Create a secrets file
cat > secrets.yaml << EOF
database:
  username: admin
  password: supersecret123
api_keys:
  stripe: sk_live_xxx
  sendgrid: SG.xxx
EOF

# Encrypt it
sops -e secrets.yaml > secrets.enc.yaml

# Or encrypt in place
sops -e -i secrets.yaml
```

## Decrypt a File

```bash
# Decrypt to stdout
sops -d secrets.enc.yaml

# Decrypt to file
sops -d secrets.enc.yaml > secrets.yaml

# Decrypt in place
sops -d -i secrets.enc.yaml
```

## Edit Encrypted File

```bash
# Opens in $EDITOR, decrypted temporarily
sops secrets.enc.yaml
```

## Files

- `secrets.yaml` - Example unencrypted secrets
- `secrets.enc.yaml` - Example encrypted secrets
- `.sops.yaml` - SOPS configuration
