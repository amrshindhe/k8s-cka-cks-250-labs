## Level 185: Image Tag Pinning

`:latest` and untagged images cause problems:
1. Different nodes may pull different versions
2. Can't reproduce deployments reliably
3. `imagePullPolicy: Always` causes unnecessary pulls
4. Security: latest could pull a compromised image

Best practice: use specific semantic versions (`1.25.3`) or image digests (`sha256:abc123...`) for complete immutability.