## Level 142: Private Registry Authentication

Private registries require credentials:
1. Create secret: `kubectl create secret docker-registry NAME --docker-server=... --docker-username=... --docker-password=...`
2. Reference in pod: `spec.imagePullSecrets: [{name: NAME}]`
3. Or attach to ServiceAccount for all pods in namespace

The secret type `kubernetes.io/dockerconfigjson` stores registry credentials.