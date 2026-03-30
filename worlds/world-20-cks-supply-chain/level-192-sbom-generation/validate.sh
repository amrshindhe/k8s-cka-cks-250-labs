#!/bin/bash
# Check if Syft or similar tool is available
SYFT=$(which syft 2>/dev/null)
TRIVY=$(which trivy 2>/dev/null)
if [ -n "$SYFT" ] || [ -n "$TRIVY" ]; then
  echo "PASS: SBOM generation tool available"
  exit 0
fi
echo "FAIL: Install syft for SBOM generation: curl -sSfL https://raw.githubusercontent.com/anchore/syft/main/install.sh | sh"
exit 1
