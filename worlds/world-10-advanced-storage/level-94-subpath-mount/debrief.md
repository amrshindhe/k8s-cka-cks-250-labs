## Level 94: Config File Overwrites Entire Directory

When you mount a ConfigMap volume to a file path like `/etc/nginx/nginx.conf`, Kubernetes replaces the entire `/etc/nginx/` directory. Use `subPath` to mount a single file without affecting other files in the directory. Caveat: subPath mounts do NOT get automatic ConfigMap updates.