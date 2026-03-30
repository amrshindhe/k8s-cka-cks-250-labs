#!/bin/bash
COSIGN=$(which cosign 2>/dev/null)
if [ -n "$COSIGN" ]; then
  echo "PASS: Cosign is available for image signing"
  exit 0
fi
echo "FAIL: Install cosign: curl -O -L https://github.com/sigstore/cosign/releases/latest/download/cosign-linux-amd64"
exit 1
