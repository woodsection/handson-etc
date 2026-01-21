#!/bin/bash
set -e

KEYS_DIR="${HOME}/.config/sops/age"
mkdir -p "$KEYS_DIR"

if [ -f "${KEYS_DIR}/keys.txt" ]; then
    echo "Keys already exist at ${KEYS_DIR}/keys.txt"
    echo "Public key:"
    grep "public key" "${KEYS_DIR}/keys.txt"
else
    echo "Generating age keys..."
    age-keygen -o "${KEYS_DIR}/keys.txt"
    echo ""
    echo "Keys generated at ${KEYS_DIR}/keys.txt"
    echo ""
    echo "Add this to your .sops.yaml:"
    echo "creation_rules:"
    echo "  - age: >-"
    grep "public key" "${KEYS_DIR}/keys.txt" | awk '{print "      "$NF}'
fi
