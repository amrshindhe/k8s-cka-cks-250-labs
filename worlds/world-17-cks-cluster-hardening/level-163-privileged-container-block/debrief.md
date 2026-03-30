## Level 163: Privileged Containers

`privileged: true` gives the container nearly full host system access:
- All Linux capabilities
- Can mount any host path
- Can see all processes
- Bypasses most security controls

Instead, add only specific needed capabilities:
```yaml
capabilities:
  add: ["NET_ADMIN"]
  drop: ["ALL"]
```