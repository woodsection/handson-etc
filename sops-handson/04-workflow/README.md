# Step 04: SOPS Workflow & CI/CD

## Goal
Integrate SOPS into your development and CI/CD workflow.

## Development Workflow

### Initial Setup (One Time)

```bash
# 1. Generate age keys
age-keygen -o ~/.config/sops/age/keys.txt

# 2. Share public key with team
cat ~/.config/sops/age/keys.txt | grep "public key"

# 3. Create .sops.yaml with all team members' public keys
```

### Daily Workflow

```bash
# 1. Edit secrets (decrypts, opens editor, re-encrypts)
sops secrets.yaml

# 2. Commit encrypted file
git add secrets.yaml
git commit -m "Update API key"
```

## CI/CD Integration

### GitHub Actions

```yaml
# .github/workflows/deploy.yaml
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Install SOPS
        run: |
          curl -LO https://github.com/getsops/sops/releases/download/v3.8.1/sops-v3.8.1.linux.amd64
          chmod +x sops-v3.8.1.linux.amd64
          sudo mv sops-v3.8.1.linux.amd64 /usr/local/bin/sops
      
      - name: Decrypt secrets
        env:
          SOPS_AGE_KEY: ${{ secrets.SOPS_AGE_KEY }}
        run: |
          sops -d secrets.yaml > secrets.dec.yaml
          
      - name: Deploy
        run: |
          # Use decrypted secrets
          export $(cat secrets.dec.yaml | yq -r 'to_entries | .[] | "\(.key)=\(.value)"')
          ./deploy.sh
```

### Store Private Key as Secret

```bash
# Get private key (the whole file content)
cat ~/.config/sops/age/keys.txt

# Add to GitHub Secrets as SOPS_AGE_KEY
```

## Multiple Environments

```yaml
# .sops.yaml
creation_rules:
  # Production secrets
  - path_regex: secrets\.prod\.yaml$
    age: >-
      age1productionkeysharedwithops...

  # Development secrets
  - path_regex: secrets\.dev\.yaml$
    age: >-
      age1developmentkeysharedwithdevs...
      
  # Default
  - age: >-
      age1defaultkey...
```

## Best Practices

1. **Never commit unencrypted secrets**
2. **Use different keys for different environments**
3. **Rotate keys periodically**
4. **Store private keys securely (not in git)**
5. **Use .gitignore for decrypted files**

```gitignore
# .gitignore
*.dec.yaml
*.decrypted.*
```
