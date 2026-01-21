# Step 01: Age Keys

## Generate Keys

```bash
# Generate a key pair
age-keygen -o keys.txt

# View public key
cat keys.txt | grep "public key"
```

## Configure SOPS

Create `.sops.yaml` in your project root:

```yaml
creation_rules:
  - age: >-
      age1yourpublickeyhere...
```

## Key Management

- **Private key**: Keep secure, never commit
- **Public key**: Can be shared, used for encryption
- In CI/CD: Store private key as a secret
