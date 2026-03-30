# 🎓 Mission Debrief: Init Container Volume Not Shared

## What Happened
Each container in a pod has its own isolated filesystem. Writing to `/tmp` inside an init container doesn't make that data visible to the main container. To share data between containers (including init containers), you must explicitly create a shared volume.

## Init Container Use Cases

```
Init containers run SEQUENTIALLY before main containers:

[Init-1: Download config] ──→ [Init-2: Validate config] ──→ [Main App: Read config]
         writes to /shared            reads /shared                 reads /shared
              ↕                            ↕                             ↕
         emptyDir volume            emptyDir volume              emptyDir volume
```

## Volume Types for Inter-Container Sharing

**emptyDir** — Temporary scratch space, lives as long as the pod:
```yaml
volumes:
- name: shared-data
  emptyDir: {}
```

**emptyDir with memory** — Uses RAM instead of disk:
```yaml
volumes:
- name: fast-tmp
  emptyDir:
    medium: Memory
    sizeLimit: 100Mi
```

## Real-World Init Container Patterns

1. **Download configuration from secret manager**
2. **Wait for dependencies** (`until nc -z db 5432; do sleep 1; done`)
3. **Database migration** before app starts
4. **Clone git repo** into shared volume
5. **Render template files** with environment values

## Real-World Incident

A startup's app container kept failing to find its SSL certificates. The init container downloaded certs to `/etc/ssl/certs` but that path wasn't mounted as a shared volume. The certs existed in the init container's ephemeral filesystem, not in the main container. Took 3 hours to debug.

## Interview Questions

**Q: "What's the order of container startup in a pod?"**
**A:** Init containers run first, in order, each must complete successfully before the next starts. Once all init containers finish, all main containers start simultaneously.

**Q: "How do you pass data from an init container to the main container?"**
**A:** Mount a shared `emptyDir` volume in both containers. Init container writes to it, main container reads from it.

## Commands

```bash
# Check init container logs
kubectl logs app-with-init -n k8squest -c config-generator

# Check main container logs
kubectl logs app-with-init -n k8squest -c app

# Inspect volumes
kubectl get pod app-with-init -n k8squest -o yaml | grep -A10 volumes
```
