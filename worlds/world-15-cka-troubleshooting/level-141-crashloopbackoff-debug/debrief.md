## Level 141: CrashLoopBackOff

CrashLoopBackOff means the container starts, crashes, and Kubernetes keeps restarting it with exponential backoff. Common causes:
1. Command exits immediately
2. Application error on startup
3. Missing dependencies/configs
4. OOMKilled

Debug: `kubectl logs <pod> --previous` to see logs before last crash.