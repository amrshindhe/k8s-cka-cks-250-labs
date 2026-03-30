## Level 143: CPU Resource Units

CPU units in Kubernetes:
- `100m` = 100 millicores = 0.1 CPU core
- `1` = 1 CPU core = 1000 millicores
- `100` = 100 CPU cores (almost never what you want!)

For most apps: 100m-500m CPU, 128Mi-512Mi memory. If requests exceed node capacity, pod stays Pending indefinitely.