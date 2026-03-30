## Level 180: ReadOnly Filesystem with emptyDirs

nginx writes to these directories at runtime:
- `/var/log/nginx/`: Access and error logs
- `/var/run/`: PID file
- `/var/cache/nginx/`: Temp files
- `/tmp/`: General temp

Mount emptyDirs for all writable paths, then enable `readOnlyRootFilesystem: true`. For real log persistence, use a sidecar log shipper.