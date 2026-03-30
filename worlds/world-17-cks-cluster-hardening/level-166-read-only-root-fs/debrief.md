## Level 166: Read-Only Root Filesystem

`readOnlyRootFilesystem: true` prevents any writes to the container filesystem. This stops:
- Malware from modifying binaries
- Config tampering
- Log file injection attacks

Most apps need some writable directories. Mount emptyDirs for: /tmp, /var/run, /var/cache. This is required by the 'restricted' PSA level.