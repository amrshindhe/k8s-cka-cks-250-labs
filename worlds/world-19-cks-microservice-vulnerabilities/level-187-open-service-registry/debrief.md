## Level 187: Registry Security

Secure your container registry:
1. **Authentication**: Require login to push/pull
2. **Authorization**: RBAC for who can push to which repos
3. **Image scanning**: Scan for CVEs before push
4. **Content trust**: Sign images with Notary/Cosign
5. **Replication policy**: Pull only from trusted registries

imagePullSecrets attach registry credentials to pods. For namespace-wide: add to default ServiceAccount.