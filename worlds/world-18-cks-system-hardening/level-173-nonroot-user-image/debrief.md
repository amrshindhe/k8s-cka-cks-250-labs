## Level 173: Non-Root Container User

Options to run non-root:
1. **Image-based**: Use image built for non-root (e.g., `nginx:unprivileged`, most bitnami images)
2. **Override**: Set `runAsUser: <uid>` in pod/container securityContext

Nginx requires port < 1024, so `nginx:unprivileged` listens on 8080 instead of 80. Combine with `NET_BIND_SERVICE` capability if you need port 80.