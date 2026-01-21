# SOPS Hands-on Tutorial

Learn SOPS - Secrets Operations for encrypted secrets management.

## Prerequisites

- sops: `brew install sops`
- age: `brew install age`

## What You'll Learn

1. **01-age-keys**: Generate encryption keys
2. **02-encrypt-decrypt**: Encrypt and decrypt files
3. **03-helm-secrets**: Use with Helm charts
4. **04-workflow**: CI/CD integration patterns

## Quick Start

```bash
cd 01-age-keys
./generate-keys.sh  # Creates age keypair
cd ../02-encrypt-decrypt
sops -e secrets.yaml > secrets.enc.yaml  # Encrypt
```

## Why SOPS?

- Encrypt secrets, commit to Git safely
- Supports multiple key management (age, AWS KMS, GCP KMS)
- Partial encryption (only values, not keys)
- Works with YAML, JSON, ENV files
