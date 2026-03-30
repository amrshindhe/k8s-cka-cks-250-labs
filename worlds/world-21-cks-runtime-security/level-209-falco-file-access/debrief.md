## Level 209: Falco Sensitive File Detection

Key Falco fields for file monitoring:
- `fd.name`: Full file path
- `open_read`: File opened for reading
- `container`: Running in container
- `proc.name`: Process that opened file

Sensitive files to monitor:
- `/etc/shadow`, `/etc/passwd`: Credential files
- `/etc/kubernetes/pki/*`: Cluster certificates
- `/root/.ssh/*`: SSH keys
- `/proc/*/mem`: Memory access