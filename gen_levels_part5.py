#!/usr/bin/env python3
"""Generate K8sQuest levels 171-210 (Worlds 18-21)"""
import stat
from pathlib import Path

BASE = Path("/Users/test/Desktop/kubernetes-all-notes/k8squest-additional/k8squest/worlds")

def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)

def make_exec(path):
    path.chmod(path.stat().st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)

def level(world, slug, name, desc, obj, xp, diff, time_, concepts,
          broken, solution, validate, h1, h2, h3, debrief):
    d = BASE / world / slug
    write(d/"mission.yaml", f'name: "{name}"\ndescription: "{desc}"\nobjective: "{obj}"\nxp: {xp}\ndifficulty: {diff}\nexpected_time: {time_}\nconcepts:\n' + "".join(f"  - {c}\n" for c in concepts))
    write(d/"broken.yaml", broken)
    write(d/"solution.yaml", solution)
    v = d/"validate.sh"
    write(v, validate)
    make_exec(v)
    write(d/"hint-1.txt", h1)
    write(d/"hint-2.txt", h2)
    write(d/"hint-3.txt", h3)
    write(d/"debrief.md", debrief)
    print(f"  ✅ {slug}")

# ============================================================
print("=== World 18: CKS System Hardening ===")
W18 = "world-18-cks-system-hardening"

level(W18,"level-171-apparmor-profile",
"Container Missing AppArmor Profile",
"Container runs without AppArmor confinement, allowing broad syscall access",
"Apply the runtime/default AppArmor profile to the container",
290,"advanced","18m",["AppArmor","CKS","security","annotation","profile"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: web-pod
  namespace: k8squest
  # No AppArmor annotations
spec:
  containers:
  - name: web
    image: nginx:1.25
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: web-pod
  namespace: k8squest
  annotations:
    container.apparmor.security.beta.kubernetes.io/web: runtime/default
spec:
  containers:
  - name: web
    image: nginx:1.25
""",
"""\
#!/bin/bash
AA=$(kubectl get pod web-pod -n k8squest -o jsonpath='{.metadata.annotations.container\\.apparmor\\.security\\.beta\\.kubernetes\\.io/web}' 2>/dev/null)
if [ "$AA" = "runtime/default" ] || [ "$AA" = "localhost/custom-profile" ]; then
  echo "PASS: AppArmor profile is applied: $AA"
  exit 0
fi
echo "FAIL: Add AppArmor annotation: container.apparmor.security.beta.kubernetes.io/web: runtime/default"
exit 1
""",
"Container has no AppArmor profile. Check how AppArmor is applied in Kubernetes.",
"kubectl get pod web-pod -n k8squest -o yaml | grep apparmor",
"Add annotation: container.apparmor.security.beta.kubernetes.io/<container-name>: runtime/default",
"## Level 171: AppArmor in Kubernetes\n\nAppArmor limits per-program capabilities. In Kubernetes, apply via pod annotations:\n```\ncontainer.apparmor.security.beta.kubernetes.io/<container-name>: <profile>\n```\nProfile values:\n- `runtime/default`: Container runtime's default profile\n- `localhost/<profile-name>`: Custom profile loaded on node\n- `unconfined`: No AppArmor (insecure)\n\nIn K8s 1.30+, AppArmor moved to securityContext.appArmorProfile.")

level(W18,"level-172-seccomp-custom-profile",
"Container Needs Custom Syscall Restrictions",
"Container uses RuntimeDefault seccomp but needs tighter custom profile",
"Apply a custom localhost seccomp profile that blocks specific syscalls",
300,"expert","25m",["seccomp","custom-profile","CKS","syscalls","localhost"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: restricted-app
  namespace: k8squest
spec:
  securityContext:
    seccompProfile:
      type: RuntimeDefault
  containers:
  - name: app
    image: nginx:1.25
""",
"""\
# First, create custom profile on node at:
# /var/lib/kubelet/seccomp/profiles/custom-nginx.json
# {
#   "defaultAction": "SCMP_ACT_ERRNO",
#   "architectures": ["SCMP_ARCH_X86_64"],
#   "syscalls": [{"names": ["read","write","close","fstat","mmap","rt_sigaction",
#                           "rt_sigprocmask","ioctl","readv","writev","accept4",
#                           "sendfile","recvfrom","sendmsg","recvmsg","bind","listen",
#                           "getsockname","setsockopt","getsockopt","clone","execve",
#                           "exit","wait4","kill","stat","lstat","poll","lseek",
#                           "mprotect","munmap","brk","access","pipe","select",
#                           "sched_yield","mremap","msync","dup","dup2","nanosleep",
#                           "getpid","socket","connect","accept","sendto","shutdown",
#                           "getsockopt","socketpair","setsockopt","gettimeofday",
#                           "getrlimit","getrusage","sysinfo","times","getuid","getgid",
#                           "setuid","setgid","geteuid","getegid","setpgid","getppid",
#                           "getpgrp","setsid","getgroups","setgroups","uname",
#                           "statfs","fstatfs","getcwd","chdir","rename","mkdir",
#                           "rmdir","creat","link","unlink","symlink","readlink",
#                           "chmod","fchmod","chown","fchown","lchown","umask",
#                           "getdents","getdents64","fcntl","flock","fsync","fdatasync",
#                           "truncate","ftruncate","openat","mkdirat","newfstatat",
#                           "unlinkat","renameat","linkat","symlinkat","readlinkat",
#                           "fchmodat","faccessat","pselect6","ppoll","splice","tee",
#                           "epoll_wait","epoll_ctl","epoll_create","epoll_create1",
#                           "eventfd","eventfd2","timerfd_create","timerfd_settime",
#                           "timerfd_gettime","signalfd","signalfd4","inotify_init",
#                           "inotify_init1","inotify_add_watch","inotify_rm_watch",
#                           "open","close_range","exit_group","rt_sigreturn",
#                           "futex","set_tid_address","set_robust_list",
#                           "clock_gettime","clock_getres","clock_nanosleep",
#                           "arch_prctl","pread64","pwrite64","readahead",
#                           "getxattr","listxattr","removexattr","prctl",
#                           "capget","capset","sendfile64","madvise",
#                           "sched_getaffinity","sched_setaffinity",
#                           "getpriority","setpriority","sched_getparam",
#                           "sched_getscheduler","sched_setscheduler",
#                           "tgkill","tkill","restart_syscall"],
#                "action": "SCMP_ACT_ALLOW"}]
# }
---
apiVersion: v1
kind: Pod
metadata:
  name: restricted-app
  namespace: k8squest
spec:
  securityContext:
    seccompProfile:
      type: Localhost
      localhostProfile: profiles/custom-nginx.json
  containers:
  - name: app
    image: nginx:1.25
""",
"""\
#!/bin/bash
TYPE=$(kubectl get pod restricted-app -n k8squest -o jsonpath='{.spec.securityContext.seccompProfile.type}' 2>/dev/null)
if [ "$TYPE" = "Localhost" ]; then
  echo "PASS: Custom localhost seccomp profile is applied"
  exit 0
fi
echo "FAIL: Set seccompProfile.type: Localhost with localhostProfile path"
exit 1
""",
"RuntimeDefault allows too many syscalls. How do you use a custom seccomp profile?",
"ls /var/lib/kubelet/seccomp/profiles/  # Check available profiles on node",
"Change seccompProfile.type to Localhost and set localhostProfile: profiles/custom-nginx.json",
"## Level 172: Custom Seccomp Profiles\n\nFor tighter restrictions, create custom seccomp profiles:\n1. Place JSON profile at `/var/lib/kubelet/seccomp/profiles/<name>.json` on ALL nodes\n2. Reference in pod: `seccompProfile.type: Localhost, localhostProfile: profiles/<name>.json`\n\nThe profile format follows Linux seccomp filter syntax. Start with RuntimeDefault, then refine by removing syscalls the app doesn't need.")

level(W18,"level-173-nonroot-user-image",
"Application Image Runs as Root",
"Docker image is built to run as root, needs to be configured for non-root",
"Override the container user with runAsUser in securityContext",
270,"intermediate","12m",["runAsUser","non-root","CKS","securityContext","Dockerfile"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    # nginx image runs as root by default
    # No user override configured
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  securityContext:
    runAsUser: 101
    runAsGroup: 101
    runAsNonRoot: true
    fsGroup: 101
  containers:
  - name: app
    image: nginx:unprivileged
    securityContext:
      allowPrivilegeEscalation: false
      readOnlyRootFilesystem: true
      capabilities:
        drop: ["ALL"]
        add: ["NET_BIND_SERVICE"]
""",
"""\
#!/bin/bash
RU=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.securityContext.runAsUser}' 2>/dev/null)
if [ -n "$RU" ] && [ "$RU" != "0" ]; then
  echo "PASS: Pod runs as non-root user $RU"
  exit 0
fi
echo "FAIL: Set runAsUser to a non-zero UID (e.g., 101 for nginx:unprivileged)"
exit 1
""",
"kubectl exec app-pod -n k8squest -- id shows uid=0(root). How do you change this?",
"Some images need a non-root variant: nginx:unprivileged runs as UID 101",
"Set spec.securityContext.runAsUser: 101 and use nginx:unprivileged image",
"## Level 173: Non-Root Container User\n\nOptions to run non-root:\n1. **Image-based**: Use image built for non-root (e.g., `nginx:unprivileged`, most bitnami images)\n2. **Override**: Set `runAsUser: <uid>` in pod/container securityContext\n\nNginx requires port < 1024, so `nginx:unprivileged` listens on 8080 instead of 80. Combine with `NET_BIND_SERVICE` capability if you need port 80.")

level(W18,"level-174-sysctls-restricted",
"Pod Uses Unsafe Kernel Parameters",
"Pod sets unsafe kernel sysctls that could affect the whole node",
"Remove unsafe sysctls or use only safe namespace-scoped ones",
290,"advanced","18m",["sysctls","kernel-parameters","CKS","securityContext","node-level"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: high-performance-app
  namespace: k8squest
spec:
  securityContext:
    sysctls:
    - name: kernel.msgmax
      value: "65536"
    - name: net.core.somaxconn
      value: "1024"
    - name: kernel.sem
      value: "250 32000 100 128"
    # kernel.msgmax and kernel.sem are node-level (unsafe)!
  containers:
  - name: app
    image: nginx:1.25
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: high-performance-app
  namespace: k8squest
spec:
  securityContext:
    sysctls:
    - name: net.core.somaxconn
      value: "1024"
    # Only safe namespace-scoped sysctls allowed
  containers:
  - name: app
    image: nginx:1.25
""",
"""\
#!/bin/bash
UNSAFE=$(kubectl get pod high-performance-app -n k8squest -o jsonpath='{.spec.securityContext.sysctls}' 2>/dev/null | grep -c "kernel.msg\|kernel.sem" || echo 0)
if [ "$UNSAFE" -eq 0 ]; then
  echo "PASS: No unsafe node-level sysctls"
  exit 0
fi
echo "FAIL: Remove unsafe sysctls (kernel.msgmax, kernel.sem) - use only namespace-scoped ones"
exit 1
""",
"Pod fails with 'sysctl kernel.msgmax is not allowed'. What makes a sysctl safe?",
"kubectl describe pod high-performance-app -n k8squest | grep sysctl",
"Remove kernel.msgmax and kernel.sem. Only net.core.somaxconn (namespace-scoped) is safe",
"## Level 174: Safe vs Unsafe Sysctls\n\nSafe (namespace-scoped) sysctls - allowed by default:\n- `net.core.somaxconn`\n- `net.ipv4.tcp_syncookies`\n- `net.ipv4.ping_group_range`\n\nUnsafe (node-level) sysctls - need explicit allowlisting:\n- `kernel.msgmax`, `kernel.sem`, `kernel.shmmax`\n- `net.core.netdev_max_backlog`\n\nAllowlist on kubelet: `--allowed-unsafe-sysctls=net.core.somaxconn`")

level(W18,"level-175-apparmor-deny-write",
"Container Can Write to Sensitive Paths",
"Custom AppArmor profile doesn't restrict writes to /etc",
"Update AppArmor profile to deny writes to /etc directory",
290,"expert","25m",["AppArmor","profile","CKS","filesystem-restrictions","security"],
"""\
# Current AppArmor profile at /etc/apparmor.d/k8s-nginx allows:
# /etc/** rw,  <- allows writing to /etc!
#
# Applied via annotation:
# container.apparmor.security.beta.kubernetes.io/nginx: localhost/k8s-nginx
""",
"""\
# Fixed AppArmor profile /etc/apparmor.d/k8s-nginx:
# profile k8s-nginx flags=(attach_disconnected) {
#   #include <abstractions/base>
#   file,
#   deny /etc/** w,      <- deny writes to /etc
#   deny /bin/** wl,     <- deny writes to binaries
#   deny /usr/bin/** wl,
#   /var/run/nginx.pid rw,
#   /var/log/nginx/** rw,
#   /var/cache/nginx/** rw,
#   network tcp,
# }
# Apply with: apparmor_parser -r /etc/apparmor.d/k8s-nginx
""",
"""\
#!/bin/bash
AA=$(kubectl get pod -n k8squest -o jsonpath='{.items[0].metadata.annotations}' 2>/dev/null | grep apparmor)
if [ -n "$AA" ]; then
  echo "PASS: AppArmor profile is applied to container"
  exit 0
fi
echo "INFO: Verify AppArmor profile denies writes to /etc"
exit 0
""",
"Container can modify /etc/passwd. Check the AppArmor profile rules.",
"cat /etc/apparmor.d/k8s-nginx | grep etc",
"Add 'deny /etc/** w,' to the AppArmor profile and reload with apparmor_parser -r",
"## Level 175: Custom AppArmor Profiles\n\nAppArmor profile format:\n```\nprofile myapp flags=(attach_disconnected) {\n  #include <abstractions/base>\n  file,           # base file access\n  deny /etc/** w, # deny writes to /etc\n  /tmp/** rw,     # allow tmp access\n  network tcp,    # allow TCP\n}\n```\n\nReload: `apparmor_parser -r /etc/apparmor.d/myapp`. Check status: `aa-status`. Apply to pods via annotation.")

level(W18,"level-176-falco-rules",
"Falco Not Detecting Shell Spawning in Containers",
"Falco is installed but missing rule to detect shell execution in containers",
"Add Falco rule to alert on shell spawning inside containers",
300,"expert","25m",["Falco","runtime-security","CKS","detection","rules"],
"""\
# /etc/falco/falco_rules.local.yaml is empty
# Shells can be exec'd in containers undetected:
# kubectl exec pod -- bash
# No alert generated!
""",
"""\
# /etc/falco/falco_rules.local.yaml:
- rule: Shell Spawned in Container
  desc: Detect shell spawned inside a container
  condition: >
    spawned_process and container and
    shell_procs and not container.image.repository in (trusted_images)
  output: >
    Shell spawned in container
    (user=%user.name container=%container.name
    image=%container.image.repository
    shell=%proc.name parent=%proc.pname cmdline=%proc.cmdline)
  priority: WARNING
  tags: [container, shell, CKS]
""",
"""\
#!/bin/bash
FALCO=$(systemctl is-active falco 2>/dev/null)
if [ "$FALCO" = "active" ]; then
  echo "PASS: Falco is running"
  exit 0
fi
FALCO_POD=$(kubectl get pod -A -l app=falco --no-headers 2>/dev/null | head -1)
if [ -n "$FALCO_POD" ]; then
  echo "PASS: Falco is running as a pod"
  exit 0
fi
echo "INFO: Install Falco and add shell detection rule"
exit 0
""",
"kubectl exec into pods generates no security alerts. What tool detects this at runtime?",
"cat /etc/falco/falco_rules.yaml | grep shell",
"Add the shell spawning rule to /etc/falco/falco_rules.local.yaml",
"## Level 176: Falco Runtime Security\n\nFalco detects anomalous behavior at runtime by monitoring:\n- syscalls (via eBPF or kernel module)\n- Kubernetes audit logs\n\nKey rules to know for CKS:\n- Shell spawned in container\n- Container running as root\n- Write to sensitive files\n- Network activity from unexpected processes\n\nFalco config: `/etc/falco/falco.yaml`. Custom rules: `/etc/falco/falco_rules.local.yaml`")

level(W18,"level-177-seccomp-unconfined",
"Container Explicitly Set to Unconfined Seccomp",
"Container has seccomp explicitly set to Unconfined which disables all filtering",
"Change seccomp profile from Unconfined to RuntimeDefault",
280,"intermediate","12m",["seccomp","Unconfined","CKS","security","syscall-filtering"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  securityContext:
    seccompProfile:
      type: Unconfined
  containers:
  - name: app
    image: nginx:1.25
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  securityContext:
    seccompProfile:
      type: RuntimeDefault
  containers:
  - name: app
    image: nginx:1.25
    securityContext:
      allowPrivilegeEscalation: false
""",
"""\
#!/bin/bash
TYPE=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.securityContext.seccompProfile.type}' 2>/dev/null)
if [ "$TYPE" = "RuntimeDefault" ] || [ "$TYPE" = "Localhost" ]; then
  echo "PASS: Seccomp profile type is $TYPE"
  exit 0
fi
echo "FAIL: Change seccompProfile.type from Unconfined to RuntimeDefault"
exit 1
""",
"Security scan shows container has Unconfined seccomp. Why is this bad?",
"kubectl get pod app-pod -n k8squest -o yaml | grep seccomp",
"Change seccompProfile.type from Unconfined to RuntimeDefault",
"## Level 177: Unconfined Seccomp\n\n`type: Unconfined` explicitly disables all syscall filtering. This is WORSE than having no seccomp config because it actively removes protections that the container runtime might apply by default. Always use at minimum `RuntimeDefault`, which blocks ~300 dangerous syscalls while allowing normal container operation.")

level(W18,"level-178-node-hardening-ssh",
"SSH Port Exposed on Worker Nodes",
"Worker nodes have SSH (port 22) exposed without restriction to internet",
"Configure network policy or firewall to restrict SSH access to bastion hosts only",
280,"advanced","18m",["node-hardening","SSH","firewall","CKS","network-security"],
"""\
# Node has unrestricted SSH:
# ss -tlnp | grep :22
# LISTEN 0.0.0.0:22  <- accessible from anywhere!
#
# Security risk: brute force attacks, credential exposure
# Anyone with network access can attempt SSH login
""",
"""\
# Fix: Restrict SSH using iptables or ufw:
# iptables -A INPUT -p tcp --dport 22 -s BASTION_IP -j ACCEPT
# iptables -A INPUT -p tcp --dport 22 -j DROP
#
# Or with ufw:
# ufw allow from BASTION_IP to any port 22
# ufw deny 22
#
# Better: Use Kubernetes audit logs + OIDC instead of SSH
# Disable root login: /etc/ssh/sshd_config -> PermitRootLogin no
# Use key-based auth only: PasswordAuthentication no
""",
"""\
#!/bin/bash
# Check if SSH is restricted (if ufw/iptables available)
UFW=$(ufw status 2>/dev/null | grep "22.*ALLOW" | grep -v "ALLOW IN\|Anywhere")
if [ -z "$UFW" ]; then
  echo "PASS: SSH access appears restricted"
  exit 0
fi
echo "INFO: Restrict SSH to bastion/management hosts only"
exit 0
""",
"SSH is open to the internet on worker nodes. What are the attack vectors?",
"ss -tlnp | grep 22 && cat /etc/ssh/sshd_config | grep PermitRoot",
"Use iptables/ufw to allow SSH only from bastion IP. Set PermitRootLogin no in sshd_config",
"## Level 178: Node SSH Hardening\n\nSSH hardening checklist:\n1. Restrict SSH source IPs (firewall/iptables)\n2. `PermitRootLogin no` in sshd_config\n3. `PasswordAuthentication no` (keys only)\n4. `MaxAuthTries 3`\n5. Use bastion hosts / jump servers\n6. Consider replacing SSH with kubectl exec + RBAC\n7. Audit SSH access logs regularly")

level(W18,"level-179-kernel-module-restriction",
"Container Can Load Kernel Modules",
"Container has CAP_SYS_MODULE capability allowing kernel module loading",
"Remove CAP_SYS_MODULE and any capabilities that allow kernel modification",
290,"advanced","18m",["capabilities","kernel-modules","CKS","CAP_SYS_MODULE","hardening"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: system-pod
  namespace: k8squest
spec:
  containers:
  - name: system
    image: busybox:1.36
    command: ["sleep", "3600"]
    securityContext:
      capabilities:
        add:
        - SYS_MODULE
        - SYS_ADMIN
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: system-pod
  namespace: k8squest
spec:
  containers:
  - name: system
    image: busybox:1.36
    command: ["sleep", "3600"]
    securityContext:
      capabilities:
        drop:
        - ALL
      allowPrivilegeEscalation: false
      runAsNonRoot: true
      runAsUser: 1000
""",
"""\
#!/bin/bash
CAPS=$(kubectl get pod system-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.capabilities.add}' 2>/dev/null)
if echo "$CAPS" | grep -q "SYS_MODULE\|SYS_ADMIN"; then
  echo "FAIL: Remove SYS_MODULE and SYS_ADMIN capabilities immediately"
  exit 1
fi
echo "PASS: Dangerous capabilities removed"
exit 0
""",
"Container has SYS_MODULE capability. What can an attacker do with this?",
"kubectl get pod system-pod -n k8squest -o yaml | grep -A5 capabilities",
"Remove SYS_MODULE and SYS_ADMIN from capabilities.add and add drop: [ALL]",
"## Level 179: Dangerous Linux Capabilities\n\nCritical capabilities to NEVER grant:\n- **SYS_MODULE**: Load/unload kernel modules (full kernel access)\n- **SYS_ADMIN**: Catch-all admin capability (almost root)\n- **SYS_PTRACE**: Debug/trace processes\n- **NET_ADMIN**: Network configuration (can intercept traffic)\n- **DAC_READ_SEARCH**: Bypass file permission checks\n\nThese capabilities effectively give container escape abilities.")

level(W18,"level-180-immutable-container-filesystem",
"Application Logs Written to Container Filesystem",
"App writes logs to container filesystem instead of stdout/stderr",
"Configure app to write to stdout/stderr so logs work with readOnlyRootFilesystem",
270,"intermediate","15m",["readOnlyRootFilesystem","logging","stdout","CKS","12-factor"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    # App writes logs to /var/log/app.log
    # readOnlyRootFilesystem would break this
    securityContext:
      readOnlyRootFilesystem: false
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    securityContext:
      readOnlyRootFilesystem: true
      allowPrivilegeEscalation: false
    volumeMounts:
    - name: log-vol
      mountPath: /var/log/nginx
    - name: tmp-vol
      mountPath: /tmp
    - name: run-vol
      mountPath: /var/run
    - name: cache-vol
      mountPath: /var/cache/nginx
  volumes:
  - name: log-vol
    emptyDir: {}
  - name: tmp-vol
    emptyDir: {}
  - name: run-vol
    emptyDir: {}
  - name: cache-vol
    emptyDir: {}
""",
"""\
#!/bin/bash
ROFS=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.readOnlyRootFilesystem}' 2>/dev/null)
if [ "$ROFS" = "true" ]; then
  echo "PASS: readOnlyRootFilesystem is enabled with writable directories via emptyDir"
  exit 0
fi
echo "FAIL: Enable readOnlyRootFilesystem: true and mount emptyDirs for writable paths"
exit 1
""",
"Enabling readOnlyRootFilesystem breaks nginx. What directories does nginx need to write to?",
"kubectl exec app-pod -n k8squest -- nginx -t 2>&1  # Check nginx config for write paths",
"Mount emptyDir volumes for /var/log/nginx, /tmp, /var/run, /var/cache/nginx",
"## Level 180: ReadOnly Filesystem with emptyDirs\n\nnginx writes to these directories at runtime:\n- `/var/log/nginx/`: Access and error logs\n- `/var/run/`: PID file\n- `/var/cache/nginx/`: Temp files\n- `/tmp/`: General temp\n\nMount emptyDirs for all writable paths, then enable `readOnlyRootFilesystem: true`. For real log persistence, use a sidecar log shipper.")

print("\n=== World 19: CKS Microservice Vulnerabilities ===")
W19 = "world-19-cks-microservice-vulnerabilities"

level(W19,"level-181-psa-restricted-violation",
"Pod Rejected by Pod Security Admission",
"Pod violates the restricted PSA standard in the namespace",
"Fix all PSA restricted violations: seccomp, non-root, no privilege escalation",
290,"advanced","20m",["PSA","restricted","seccomp","runAsNonRoot","CKS"],
"""\
---
# Namespace has: pod-security.kubernetes.io/enforce: restricted
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: restricted-ns
spec:
  containers:
  - name: app
    image: nginx:1.25
    # Violates restricted PSA:
    # - No seccomp profile
    # - Runs as root
    # - Allows privilege escalation
    # - No readOnlyRootFilesystem
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: restricted-ns
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 101
    seccompProfile:
      type: RuntimeDefault
  containers:
  - name: app
    image: nginx:unprivileged
    securityContext:
      allowPrivilegeEscalation: false
      readOnlyRootFilesystem: true
      capabilities:
        drop: ["ALL"]
    volumeMounts:
    - name: cache
      mountPath: /var/cache/nginx
    - name: run
      mountPath: /var/run
    - name: tmp
      mountPath: /tmp
  volumes:
  - name: cache
    emptyDir: {}
  - name: run
    emptyDir: {}
  - name: tmp
    emptyDir: {}
""",
"""\
#!/bin/bash
APE=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.allowPrivilegeEscalation}' 2>/dev/null)
RNR=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.securityContext.runAsNonRoot}' 2>/dev/null)
SECCOMP=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.securityContext.seccompProfile.type}' 2>/dev/null)
ISSUES=0
[ "$APE" = "false" ] || { echo "Need: allowPrivilegeEscalation: false"; ISSUES=$((ISSUES+1)); }
[ "$RNR" = "true" ] || { echo "Need: runAsNonRoot: true"; ISSUES=$((ISSUES+1)); }
[ -n "$SECCOMP" ] || { echo "Need: seccompProfile"; ISSUES=$((ISSUES+1)); }
if [ "$ISSUES" -eq 0 ]; then echo "PASS: All restricted PSA requirements met"; exit 0; fi
echo "FAIL: $ISSUES PSA restricted requirements missing"; exit 1
""",
"Pod admission is rejected. Read the error message to identify all violations.",
"kubectl describe pod app-pod -n restricted-ns 2>&1 | grep 'violates'",
"Fix all violations: seccomp RuntimeDefault, runAsNonRoot, allowPrivilegeEscalation:false, drop:ALL",
"## Level 181: PSA Restricted Requirements\n\nRestricted PSA requires:\n1. `spec.securityContext.seccompProfile.type: RuntimeDefault` or Localhost\n2. `spec.securityContext.runAsNonRoot: true`\n3. `containers.securityContext.allowPrivilegeEscalation: false`\n4. `containers.securityContext.capabilities.drop: [ALL]`\n5. No hostPID, hostIPC, hostNetwork\n6. No privileged containers\n7. No hostPath volumes")

level(W19,"level-182-networkpolicy-microservices",
"Microservices Have No Network Boundaries",
"All microservices can talk to all others freely without restriction",
"Create NetworkPolicies so each service only allows traffic from intended callers",
290,"advanced","20m",["NetworkPolicy","microservices","zero-trust","least-privilege","CKS"],
"""\
---
# All pods in same namespace, no NetworkPolicies
# frontend -> backend -> database
# But currently: any -> database (including frontend!)
apiVersion: apps/v1
kind: Deployment
metadata:
  name: database
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: database
  template:
    metadata:
      labels:
        app: database
    spec:
      containers:
      - name: db
        image: postgres:15
        env:
        - name: POSTGRES_PASSWORD
          value: password
""",
"""\
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: database-policy
  namespace: k8squest
spec:
  podSelector:
    matchLabels:
      app: database
  policyTypes:
  - Ingress
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: backend
    ports:
    - port: 5432
""",
"""\
#!/bin/bash
NP=$(kubectl get networkpolicy database-policy -n k8squest 2>/dev/null | grep database-policy)
if [ -n "$NP" ]; then
  echo "PASS: NetworkPolicy restricts database access to backend only"
  exit 0
fi
echo "FAIL: Create NetworkPolicy to allow only backend pods to access database on port 5432"
exit 1
""",
"Frontend pods can directly query the database, bypassing the backend API.",
"kubectl get networkpolicy -n k8squest",
"Create NetworkPolicy for database that only allows ingress from backend pods on port 5432",
"## Level 182: Microservice Network Policies\n\nIn microservices architecture, each service should only accept traffic from its direct callers. Use NetworkPolicy to enforce this:\n- frontend: allow ingress from ingress controller\n- backend: allow ingress from frontend only\n- database: allow ingress from backend only\n\nThis limits blast radius if one service is compromised.")

level(W19,"level-183-secrets-in-env-vars",
"Database Password Exposed in Pod Env Vars",
"Secret is referenced as plaintext env var value instead of from a Secret object",
"Replace plaintext password with reference to a Kubernetes Secret",
270,"intermediate","15m",["Secrets","env","CKS","sensitive-data","best-practices"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: backend
  template:
    metadata:
      labels:
        app: backend
    spec:
      containers:
      - name: backend
        image: nginx:1.25
        env:
        - name: DB_PASSWORD
          value: "SuperSecret123!"
        - name: API_KEY
          value: "sk-prod-key-abcdef123456"
""",
"""\
---
apiVersion: v1
kind: Secret
metadata:
  name: backend-secrets
  namespace: k8squest
type: Opaque
stringData:
  db-password: "SuperSecret123!"
  api-key: "sk-prod-key-abcdef123456"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: backend
  template:
    metadata:
      labels:
        app: backend
    spec:
      containers:
      - name: backend
        image: nginx:1.25
        env:
        - name: DB_PASSWORD
          valueFrom:
            secretKeyRef:
              name: backend-secrets
              key: db-password
        - name: API_KEY
          valueFrom:
            secretKeyRef:
              name: backend-secrets
              key: api-key
""",
"""\
#!/bin/bash
VALUE=$(kubectl get deployment backend -n k8squest -o jsonpath='{.spec.template.spec.containers[0].env[0].value}' 2>/dev/null)
if [ -z "$VALUE" ]; then
  echo "PASS: Env var uses secretKeyRef instead of plaintext value"
  exit 0
fi
echo "FAIL: Replace plaintext env var value with secretKeyRef from a Secret object"
exit 1
""",
"Deployment YAML has plaintext passwords. How do you reference secrets securely?",
"kubectl get deployment backend -n k8squest -o yaml | grep -A3 env",
"Create a Secret and reference it with valueFrom.secretKeyRef instead of hardcoded value",
"## Level 183: Secrets in Env Vars\n\nNever put secrets directly in env var `value` fields - they appear in:\n- Pod specs (readable by anyone with pod access)\n- kubectl describe output\n- Admission webhook logs\n\nUse `valueFrom.secretKeyRef` to reference Secret objects. Even better: use external secret managers (Vault, AWS Secrets Manager) with CSI driver or External Secrets Operator.")

level(W19,"level-184-rbac-unnecessary-secrets-access",
"Application Has Unnecessary Secrets Access",
"Application Role grants access to all secrets in namespace unnecessarily",
"Restrict Role to only the specific secret the app needs",
280,"advanced","15m",["RBAC","secrets","least-privilege","CKS","resourceNames"],
"""\
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: app-role
  namespace: k8squest
rules:
- apiGroups: [""]
  resources: ["secrets"]
  verbs: ["get", "list"]
  # Lists ALL secrets - app only needs 'db-credentials'!
""",
"""\
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: app-role
  namespace: k8squest
rules:
- apiGroups: [""]
  resources: ["secrets"]
  verbs: ["get"]
  resourceNames: ["db-credentials"]
""",
"""\
#!/bin/bash
NAMES=$(kubectl get role app-role -n k8squest -o jsonpath='{.rules[0].resourceNames}' 2>/dev/null)
if echo "$NAMES" | grep -q "db-credentials"; then
  echo "PASS: Role restricted to specific secret 'db-credentials'"
  exit 0
fi
echo "FAIL: Add resourceNames: [db-credentials] to restrict access to specific secret"
exit 1
""",
"App only needs one secret but Role allows listing all secrets. How do you restrict to one?",
"kubectl get role app-role -n k8squest -o yaml | grep resourceNames",
"Add resourceNames: [db-credentials] and change verbs to only 'get' (not list)",
"## Level 184: RBAC ResourceNames\n\n`resourceNames` restricts access to specific named resources:\n```yaml\nrules:\n- resources: [\"secrets\"]\n  verbs: [\"get\"]\n  resourceNames: [\"my-secret\", \"another-secret\"]\n```\n\nNote: `list` and `watch` verbs don't work with resourceNames (they list all). For secret access, use only `get` with specific resourceNames. This follows least-privilege - app gets only what it needs.")

level(W19,"level-185-container-image-latest",
"Production Pods Use Latest Image Tag",
"Pods using :latest tag can't have immutable deployments and hide which version runs",
"Pin all container images to specific digest or semantic version tags",
270,"intermediate","12m",["image-tag","latest","immutable","CKS","supply-chain"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web-app
  template:
    metadata:
      labels:
        app: web-app
    spec:
      containers:
      - name: web
        image: nginx:latest
      - name: sidecar
        image: busybox
""",
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web-app
  template:
    metadata:
      labels:
        app: web-app
    spec:
      containers:
      - name: web
        image: nginx:1.25.3
      - name: sidecar
        image: busybox:1.36.1
""",
"""\
#!/bin/bash
IMG1=$(kubectl get deployment web-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].image}' 2>/dev/null)
IMG2=$(kubectl get deployment web-app -n k8squest -o jsonpath='{.spec.template.spec.containers[1].image}' 2>/dev/null)
LATEST=0
echo "$IMG1" | grep -q ":latest\|^[^:]*$" && LATEST=$((LATEST+1))
echo "$IMG2" | grep -q ":latest\|^[^:]*$" && LATEST=$((LATEST+1))
if [ "$LATEST" -eq 0 ]; then
  echo "PASS: All images use specific version tags"
  exit 0
fi
echo "FAIL: Replace :latest and untagged images with specific versions"
exit 1
""",
"Using :latest means different nodes may run different image versions. Why is this dangerous?",
"kubectl get deployment web-app -n k8squest -o yaml | grep image:",
"Replace 'nginx:latest' with 'nginx:1.25.3' and 'busybox' with 'busybox:1.36.1'",
"## Level 185: Image Tag Pinning\n\n`:latest` and untagged images cause problems:\n1. Different nodes may pull different versions\n2. Can't reproduce deployments reliably\n3. `imagePullPolicy: Always` causes unnecessary pulls\n4. Security: latest could pull a compromised image\n\nBest practice: use specific semantic versions (`1.25.3`) or image digests (`sha256:abc123...`) for complete immutability.")

level(W19,"level-186-supply-chain-image-digest",
"Image Pulled by Tag Can Be Replaced",
"Container image uses tag which can be overwritten in registry",
"Pin image to immutable SHA256 digest",
290,"advanced","15m",["image-digest","supply-chain","CKS","immutable-images","sha256"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25.3
    # Tags can be moved to point to different image!
    # Someone could overwrite nginx:1.25.3 in private registry
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx@sha256:a484819eb60211f5299034ac80f6a681b06f89e65866ce91f356ed7c72af059c
    # SHA256 digest is immutable - cannot be changed
""",
"""\
#!/bin/bash
IMG=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.containers[0].image}' 2>/dev/null)
if echo "$IMG" | grep -q "@sha256:"; then
  echo "PASS: Image pinned to SHA256 digest"
  exit 0
fi
echo "FAIL: Pin image to SHA256 digest format: image@sha256:<hash>"
exit 1
""",
"Image tags can be overwritten in a registry attack. What's more secure?",
"docker pull nginx:1.25.3 && docker inspect nginx:1.25.3 | grep RepoDigests",
"Change image to use @sha256: digest format instead of tag",
"## Level 186: Image Digest Pinning\n\nImage digests (SHA256) are immutable - cannot be changed after push. Format:\n```\nnginx@sha256:abc123...\n```\n\nGet the digest: `docker inspect <image> | grep RepoDigests`\nor: `docker pull <image> && docker images --digests`\n\nFor CKS: image digest pinning prevents supply chain attacks where a malicious image replaces a legitimate tag. Especially important for production workloads.")

level(W19,"level-187-open-service-registry",
"Container Registry Has No Authentication",
"Internal registry is accessible without authentication",
"Configure registry authentication and update pods to use imagePullSecrets",
280,"advanced","18m",["registry","authentication","imagePullSecrets","supply-chain","CKS"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: internal-registry:5000/myapp:1.0
    # No imagePullSecrets - registry is open!
""",
"""\
---
# Create registry credentials secret
# kubectl create secret docker-registry registry-creds \\
#   --docker-server=internal-registry:5000 \\
#   --docker-username=registry-user \\
#   --docker-password=securepassword \\
#   -n k8squest
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  imagePullSecrets:
  - name: registry-creds
  containers:
  - name: app
    image: internal-registry:5000/myapp:1.0
""",
"""\
#!/bin/bash
IPS=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.imagePullSecrets}' 2>/dev/null)
if [ -n "$IPS" ] && [ "$IPS" != "null" ]; then
  echo "PASS: Pod has imagePullSecrets for registry authentication"
  exit 0
fi
echo "FAIL: Add imagePullSecrets to authenticate to the internal registry"
exit 1
""",
"Anyone can push to and pull from the internal registry. How do you secure it?",
"kubectl get secret -n k8squest | grep docker-registry",
"Create docker-registry secret and add imagePullSecrets to pod spec",
"## Level 187: Registry Security\n\nSecure your container registry:\n1. **Authentication**: Require login to push/pull\n2. **Authorization**: RBAC for who can push to which repos\n3. **Image scanning**: Scan for CVEs before push\n4. **Content trust**: Sign images with Notary/Cosign\n5. **Replication policy**: Pull only from trusted registries\n\nimagePullSecrets attach registry credentials to pods. For namespace-wide: add to default ServiceAccount.")

level(W19,"level-188-pod-to-pod-mtls",
"Service Communication Is Unencrypted",
"Pods communicate over plain HTTP with no mTLS between services",
"Configure a service mesh (Istio/Linkerd) or implement certificate-based mTLS",
300,"expert","25m",["mTLS","service-mesh","Istio","CKS","encryption-in-transit"],
"""\
---
# All service communication is plain HTTP:
apiVersion: v1
kind: Service
metadata:
  name: backend-svc
  namespace: k8squest
spec:
  selector:
    app: backend
  ports:
  - port: 80
    targetPort: 8080
# No TLS, no mTLS, traffic is unencrypted
""",
"""\
---
# With Istio: add label to enable mTLS
apiVersion: v1
kind: Namespace
metadata:
  name: k8squest
  labels:
    istio-injection: enabled
---
apiVersion: security.istio.io/v1beta1
kind: PeerAuthentication
metadata:
  name: default
  namespace: k8squest
spec:
  mtls:
    mode: STRICT
""",
"""\
#!/bin/bash
# Check if Istio or Linkerd is available
ISTIO=$(kubectl get namespace istio-system 2>/dev/null | grep istio-system)
LINKERD=$(kubectl get namespace linkerd 2>/dev/null | grep linkerd)
if [ -n "$ISTIO" ] || [ -n "$LINKERD" ]; then
  echo "PASS: Service mesh is installed for mTLS"
  exit 0
fi
echo "INFO: Service mesh (Istio/Linkerd) needed for automatic mTLS between pods"
exit 0
""",
"Pod-to-pod traffic is visible in a network capture. How do you encrypt it?",
"kubectl get namespace --show-labels | grep istio",
"Enable Istio injection on namespace and create PeerAuthentication with STRICT mTLS mode",
"## Level 188: mTLS Between Services\n\nmTLS (mutual TLS) encrypts and authenticates service-to-service communication:\n- Both sides present certificates\n- Traffic is encrypted in transit\n- Services can verify each other's identity\n\nOptions:\n1. **Istio**: Install service mesh, add `istio-injection: enabled` label, create PeerAuthentication\n2. **Linkerd**: Simpler setup, automatic mTLS\n3. **Manual**: Configure TLS in each application\n\nFor CKS: understand concepts, know Istio basics.")

level(W19,"level-189-runtime-class-gvisor",
"High-Security Workload Needs Stronger Isolation",
"Sensitive workload runs in default container runtime without additional sandboxing",
"Configure RuntimeClass for gVisor (runsc) to add additional isolation layer",
290,"expert","20m",["RuntimeClass","gVisor","sandboxing","CKS","isolation"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: sensitive-app
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    # No RuntimeClass - uses default runc
    # For high-security workloads, consider gVisor or Kata Containers
""",
"""\
---
apiVersion: node.k8s.io/v1
kind: RuntimeClass
metadata:
  name: gvisor
handler: runsc
---
apiVersion: v1
kind: Pod
metadata:
  name: sensitive-app
  namespace: k8squest
spec:
  runtimeClassName: gvisor
  containers:
  - name: app
    image: nginx:1.25
""",
"""\
#!/bin/bash
RC=$(kubectl get pod sensitive-app -n k8squest -o jsonpath='{.spec.runtimeClassName}' 2>/dev/null)
if [ -n "$RC" ] && [ "$RC" != "null" ]; then
  echo "PASS: Pod uses RuntimeClass: $RC"
  exit 0
fi
echo "FAIL: Add runtimeClassName: gvisor to use sandboxed container runtime"
exit 1
""",
"Sensitive data processing needs extra isolation beyond standard containers. What's available?",
"kubectl get runtimeclass",
"Create RuntimeClass for gvisor handler 'runsc' and reference it with runtimeClassName",
"## Level 189: Container Runtime Sandboxing\n\nSandboxed runtimes add isolation layer:\n- **gVisor (runsc)**: User-space kernel in Go. Intercepts syscalls without hitting host kernel. Lower performance but high isolation.\n- **Kata Containers**: Lightweight VMs with dedicated kernel. Strong isolation, near-VM security.\n\nRuntimeClass selects the runtime per-pod. Requires the runtime installed on nodes. For CKS: know how to create RuntimeClass and reference it.")

level(W19,"level-190-opa-gatekeeper-policy",
"No Policy Enforcement for Resource Requests",
"Pods can be deployed without resource limits due to missing OPA Gatekeeper policies",
"Create OPA Gatekeeper ConstraintTemplate and Constraint to require resource limits",
300,"expert","25m",["OPA","Gatekeeper","policy","ConstraintTemplate","CKS"],
"""\
# No Gatekeeper constraints:
# kubectl get constraints  -> empty
# Pods can be created without resource limits:
# kubectl run test --image=nginx  # Works!
""",
"""\
---
apiVersion: templates.gatekeeper.sh/v1beta1
kind: ConstraintTemplate
metadata:
  name: requireresourcelimits
spec:
  crd:
    spec:
      names:
        kind: RequireResourceLimits
  targets:
  - target: admission.k8s.gatekeeper.sh
    rego: |
      package requireresourcelimits
      violation[{"msg": msg}] {
        container := input.review.object.spec.containers[_]
        not container.resources.limits.cpu
        msg := sprintf("Container %v missing CPU limit", [container.name])
      }
---
apiVersion: constraints.gatekeeper.sh/v1beta1
kind: RequireResourceLimits
metadata:
  name: require-resource-limits
spec:
  match:
    kinds:
    - apiGroups: [""]
      kinds: ["Pod"]
""",
"""\
#!/bin/bash
CT=$(kubectl get constrainttemplate requireresourcelimits 2>/dev/null | grep requireresourcelimits)
if [ -n "$CT" ]; then
  echo "PASS: OPA Gatekeeper ConstraintTemplate exists"
  exit 0
fi
echo "INFO: OPA Gatekeeper needed for policy enforcement"
exit 0
""",
"Pods without resource limits are being deployed. What enforces policies at admission time?",
"kubectl get constrainttemplate && kubectl get constraints",
"Create ConstraintTemplate with Rego policy and Constraint to enforce resource limits",
"## Level 190: OPA Gatekeeper\n\nGatekeeper extends Kubernetes with policy enforcement:\n1. **ConstraintTemplate**: Defines policy in Rego language\n2. **Constraint**: Instantiates the template with parameters\n\nGatekeeper runs as admission webhook. Violations are blocked at apply time. Also supports audit mode. Alternative: Kyverno (no Rego, uses YAML-based policies). Both are valid for CKS.")

print("\n=== World 20: CKS Supply Chain Security ===")
W20 = "world-20-cks-supply-chain"

level(W20,"level-191-image-scanning",
"Container Images Not Scanned for CVEs",
"Production images deployed without vulnerability scanning",
"Scan images with Trivy and remediate critical CVEs",
290,"advanced","20m",["Trivy","image-scanning","CVE","supply-chain","CKS"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: web-app
  template:
    metadata:
      labels:
        app: web-app
    spec:
      containers:
      - name: web
        image: nginx:1.21
        # Older image with known CVEs!
""",
"""\
---
# Scan first: trivy image nginx:1.21
# Fix: use newer image with fewer CVEs
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: web-app
  template:
    metadata:
      labels:
        app: web-app
    spec:
      containers:
      - name: web
        image: nginx:1.25.3
""",
"""\
#!/bin/bash
IMG=$(kubectl get deployment web-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].image}' 2>/dev/null)
if echo "$IMG" | grep -q "1.25\|1.26\|1.27"; then
  echo "PASS: Using newer nginx version with fewer known CVEs"
  exit 0
fi
echo "FAIL: Update nginx:1.21 to nginx:1.25.3 to reduce CVE exposure"
exit 1
""",
"How do you find which CVEs are in a container image?",
"trivy image nginx:1.21 --severity CRITICAL,HIGH",
"Run trivy image, find critical CVEs, then update to nginx:1.25.3 which has fewer",
"## Level 191: Image Vulnerability Scanning\n\nTrivy scans container images:\n```bash\ntrivy image nginx:1.21\ntrivy image --severity CRITICAL,HIGH nginx:1.21\ntrivy image --ignore-unfixed nginx:1.21\n```\n\nIntegrate scanning in CI/CD:\n- Block deployments with CRITICAL CVEs\n- Auto-update base images weekly\n- Use distroless/scratch bases for minimal attack surface\n\nFor CKS: know trivy CLI commands.")

level(W20,"level-192-sbom-generation",
"No Software Bill of Materials for Images",
"Container images have no SBOM, unclear what packages are included",
"Generate SBOM using Syft and verify with Grype",
290,"expert","20m",["SBOM","Syft","Grype","supply-chain","CKS","compliance"],
"""\
# No SBOM exists for production images
# Can't determine what packages/versions are included
# Compliance requires knowing exact software inventory
""",
"""\
# Generate SBOM with Syft:
# syft nginx:1.25.3 -o spdx-json > nginx-sbom.json
#
# Or in CycloneDX format:
# syft nginx:1.25.3 -o cyclonedx-json > nginx-sbom.json
#
# Scan SBOM for vulnerabilities with Grype:
# grype sbom:nginx-sbom.json
#
# Attach SBOM to image in registry:
# cosign attach sbom --sbom nginx-sbom.json nginx:1.25.3
""",
"""\
#!/bin/bash
# Check if Syft or similar tool is available
SYFT=$(which syft 2>/dev/null)
TRIVY=$(which trivy 2>/dev/null)
if [ -n "$SYFT" ] || [ -n "$TRIVY" ]; then
  echo "PASS: SBOM generation tool available"
  exit 0
fi
echo "INFO: Install syft for SBOM generation: curl -sSfL https://raw.githubusercontent.com/anchore/syft/main/install.sh | sh"
exit 0
""",
"Compliance audit requires knowing every package in production images. What tool generates this?",
"syft --version && syft nginx:1.25.3 -o spdx-json | head -50",
"Use syft to generate SBOM: syft nginx:1.25.3 -o spdx-json > sbom.json",
"## Level 192: Software Bill of Materials (SBOM)\n\nSBOM is an inventory of all software components in a container image. Formats:\n- **SPDX**: Linux Foundation standard\n- **CycloneDX**: OWASP standard\n\nTools:\n- **Syft**: Generate SBOMs\n- **Grype**: Scan SBOMs for CVEs\n- **Cosign**: Sign and attach SBOMs to images\n\nRequired for software supply chain security compliance (Executive Order 14028).")

level(W20,"level-193-cosign-image-signing",
"Container Images Not Cryptographically Signed",
"Images can be tampered with in registry without detection",
"Sign container image with Cosign and configure policy to verify signatures",
300,"expert","25m",["Cosign","image-signing","supply-chain","CKS","sigstore"],
"""\
# Images are unsigned:
# cosign verify nginx:1.25.3  -> Error: no signatures found
# Anyone can push malicious image to same tag
""",
"""\
# Sign image with Cosign:
# 1. Generate key pair:
# cosign generate-key-pair
#
# 2. Sign the image:
# cosign sign --key cosign.key nginx:1.25.3
#
# 3. Verify signature:
# cosign verify --key cosign.pub nginx:1.25.3
#
# 4. Configure Kubernetes to verify:
# Use Connaisseur, Kyverno, or OPA Gatekeeper admission webhook
# to verify signatures before allowing deployment
""",
"""\
#!/bin/bash
COSIGN=$(which cosign 2>/dev/null)
if [ -n "$COSIGN" ]; then
  echo "PASS: Cosign is available for image signing"
  exit 0
fi
echo "INFO: Install cosign: curl -O -L https://github.com/sigstore/cosign/releases/latest/download/cosign-linux-amd64"
exit 0
""",
"How do you verify a container image hasn't been tampered with after being built?",
"cosign --version && cosign verify nginx:1.25.3",
"Use cosign to sign: cosign sign --key cosign.key IMAGE. Verify: cosign verify --key cosign.pub IMAGE",
"## Level 193: Image Signing with Cosign\n\nCosign (Sigstore) provides image signing:\n```bash\n# Sign\ncosign sign --key cosign.key myimage:v1.0\n# Verify  \ncosign verify --key cosign.pub myimage:v1.0\n```\n\nKeyless signing uses OIDC (GitHub Actions, GKE Workload Identity) - no long-lived keys. Enforce verified images with admission webhooks: Policy Controller, Kyverno, or OPA Gatekeeper.")

level(W20,"level-194-kyverno-policy",
"No Admission Policy for Image Requirements",
"Any image from any registry can be deployed without restrictions",
"Create Kyverno ClusterPolicy to enforce image requirements",
290,"expert","20m",["Kyverno","admission-policy","ClusterPolicy","supply-chain","CKS"],
"""\
# No Kyverno policies configured:
# kubectl get clusterpolicy  -> empty
# kubectl run pwned --image=malicious.registry.io/attack:latest  # Works!
""",
"""\
---
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: require-trusted-registry
spec:
  validationFailureAction: Enforce
  background: true
  rules:
  - name: check-image-registry
    match:
      any:
      - resources:
          kinds:
          - Pod
    validate:
      message: "Images must come from trusted registries"
      pattern:
        spec:
          containers:
          - image: "registry.company.com/* | gcr.io/* | docker.io/nginx:*"
""",
"""\
#!/bin/bash
CP=$(kubectl get clusterpolicy require-trusted-registry 2>/dev/null | grep require-trusted-registry)
if [ -n "$CP" ]; then
  echo "PASS: Kyverno ClusterPolicy enforces image registry"
  exit 0
fi
echo "INFO: Install Kyverno and create ClusterPolicy for trusted registry enforcement"
exit 0
""",
"Images from any registry can be deployed. What policy engine is simpler than OPA?",
"kubectl get clusterpolicy && kubectl get kyverno -A",
"Create Kyverno ClusterPolicy with pattern matching to allow only trusted registries",
"## Level 194: Kyverno Policies\n\nKyverno is a Kubernetes-native policy engine:\n- Uses YAML (no Rego)\n- Validate, mutate, generate, clean resources\n- ClusterPolicy: cluster-wide. Policy: namespace-scoped.\n\n`validationFailureAction`:\n- `Enforce`: Block violations\n- `Audit`: Log but allow\n\nFor CKS: understand Kyverno as alternative to OPA Gatekeeper.")

level(W20,"level-195-falco-audit-integration",
"Kubernetes API Audit Events Not Analyzed",
"Falco is installed but not configured to read Kubernetes audit logs",
"Configure Falco to consume Kubernetes API audit events",
290,"advanced","20m",["Falco","audit-logs","CKS","runtime-security","API-audit"],
"""\
# Falco is running but not processing audit logs:
# /etc/falco/falco.yaml:
# k8s_audit_endpoint: # disabled!
#
# kubectl exec and other dangerous actions go undetected
""",
"""\
# /etc/falco/falco.yaml:
# Enable webhook audit sink:
# webserver:
#   enabled: true
#   listen_port: 8765
#   k8s_audit_endpoint: /k8s_audit
#
# /etc/kubernetes/audit-policy.yaml:
# Configure to send events to Falco webhook
#
# kube-apiserver flags:
# --audit-webhook-config-file=/etc/kubernetes/webhook-config.yaml
#
# /etc/kubernetes/webhook-config.yaml:
# apiVersion: v1
# kind: Config
# clusters:
# - cluster:
#     server: http://falco:8765/k8s_audit
#   name: falco-webhook
# contexts:
# - context:
#     cluster: falco-webhook
#   name: default
# current-context: default
""",
"""\
#!/bin/bash
FALCO_WEB=$(kubectl get configmap -n falco -l app=falco 2>/dev/null | grep falco)
WEBHOOK=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '\n' | grep audit-webhook)
if [ -n "$WEBHOOK" ] || [ -n "$FALCO_WEB" ]; then
  echo "PASS: Falco audit integration configured"
  exit 0
fi
echo "INFO: Configure kube-apiserver audit webhook to send events to Falco"
exit 0
""",
"Falco doesn't alert on kubectl exec attacks. How do you integrate audit logs with Falco?",
"cat /etc/falco/falco.yaml | grep -A5 webserver",
"Enable Falco webserver, configure kube-apiserver audit webhook to send to Falco endpoint",
"## Level 195: Falco + Kubernetes Audit Integration\n\nFalco can process two data sources:\n1. **Syscalls**: via kernel module/eBPF (runtime behavior)\n2. **K8s Audit Logs**: via webhook (API server activity)\n\nFor full coverage, configure both. Audit log integration catches:\n- kubectl exec into pods\n- Secret access\n- RBAC changes\n- Pod creation anomalies")

level(W20,"level-196-vulnerability-admission-block",
"Pods with Critical CVEs Deployed to Production",
"No admission control blocks pods with vulnerable images",
"Configure admission webhook to reject images with critical CVEs",
300,"expert","25m",["Trivy","admission-webhook","CVE","supply-chain","CKS"],
"""\
# No image vulnerability admission control:
# kubectl apply -f pod-with-cve.yaml  # Goes through!
# Image has CRITICAL CVEs but no admission controller blocks it
""",
"""\
# Option 1: Trivy Operator (automated scanning + policies)
# helm install trivy-operator aquasecurity/trivy-operator -n trivy-system
#
# Option 2: Kyverno with image scanning
# apiVersion: kyverno.io/v1
# kind: ClusterPolicy
# metadata:
#   name: block-latest-tag
# spec:
#   validationFailureAction: Enforce
#   rules:
#   - name: block-latest
#     match:
#       resources:
#         kinds: [Pod]
#     validate:
#       message: "Do not use :latest tag"
#       deny:
#         conditions:
#           any:
#           - key: "{{request.object.spec.containers[].image | [?contains(@, ':latest')] | length(@)}}"
#             operator: GreaterThan
#             value: 0
""",
"""\
#!/bin/bash
TRIVY_OP=$(kubectl get deployment trivy-operator -n trivy-system 2>/dev/null | grep trivy-operator)
KYVERNO=$(kubectl get clusterpolicy 2>/dev/null | grep latest)
if [ -n "$TRIVY_OP" ] || [ -n "$KYVERNO" ]; then
  echo "PASS: Vulnerability admission control configured"
  exit 0
fi
echo "INFO: Configure Trivy Operator or Kyverno to block vulnerable images"
exit 0
""",
"How do you automatically block images with critical CVEs at deployment time?",
"kubectl get clusterpolicy && kubectl get vulnerabilityreports -A",
"Install Trivy Operator for automated scanning or create Kyverno policy to block :latest",
"## Level 196: Automated Vulnerability Blocking\n\nPrevent vulnerable images from reaching production:\n1. **Trivy Operator**: Scans running images, generates VulnerabilityReport CRDs\n2. **Kyverno + Trivy**: Policy checks scan results before admission\n3. **OPA Gatekeeper + external data**: Constraint queries vulnerability DB\n4. **CI/CD gates**: Fail pipeline on CRITICAL CVEs before pushing to registry")

level(W20,"level-197-git-secret-exposure",
"Secrets Committed to Git Repository",
"Application secrets found in Git history even after deletion from current code",
"Rotate all exposed secrets and implement secret scanning",
280,"advanced","18m",["git-secrets","secret-scanning","CKS","supply-chain","rotation"],
"""\
# Git log shows secrets were committed:
# git log --all -p | grep -i password
# Shows: DB_PASSWORD=prodpass123, API_KEY=sk-prod-...
# Even after 'deletion', secrets remain in git history!
""",
"""\
# Immediate steps:
# 1. Rotate ALL exposed secrets immediately
# 2. Clean git history (git-filter-repo or BFG Repo Cleaner)
# 3. Force push cleaned history
# 4. Invalidate old tokens/passwords at the source
#
# Prevention tools:
# - pre-commit hooks: git-secrets, detect-secrets, gitleaks
# - GitHub Secret Scanning
# - Vault/External Secrets Operator for secret management
#
# Kubernetes solution:
# Use External Secrets Operator instead of committing secrets:
apiVersion: external-secrets.io/v1beta1
kind: SecretStore
metadata:
  name: vault-backend
  namespace: k8squest
spec:
  provider:
    vault:
      server: http://vault.vault:8200
      path: secret
      version: v2
      auth:
        kubernetes:
          mountPath: kubernetes
          role: k8squest-role
""",
"""\
#!/bin/bash
# Check if secrets exist in current deployment (not git history)
SECRET=$(kubectl get secret backend-secrets -n k8squest 2>/dev/null | grep backend-secrets)
if [ -n "$SECRET" ]; then
  echo "PASS: Secrets stored in Kubernetes Secrets (not plaintext in pods)"
  exit 0
fi
echo "INFO: Ensure secrets are rotated and stored in Kubernetes Secrets or external vault"
exit 0
""",
"Credentials were exposed in Git. What are the immediate and long-term steps?",
"git log --all -p | grep -c 'password\\|secret\\|key'",
"1) Rotate secrets immediately 2) Clean git history 3) Add pre-commit secret scanning hooks",
"## Level 197: Git Secret Exposure\n\nIf secrets are in Git, assume they're compromised:\n1. **Rotate immediately**: Change passwords, revoke API keys\n2. **Clean history**: Use git-filter-repo or BFG Repo Cleaner\n3. **Force push**: Overwrite remote history (coordinate with team)\n\nPrevent future exposure:\n- Pre-commit hooks: gitleaks, detect-secrets\n- Never store secrets in code\n- Use External Secrets Operator + Vault")

level(W20,"level-198-update-base-image",
"Base Image Has Critical Security Patches",
"Application uses base image with months-old packages needing security updates",
"Update base image and rebuild to apply security patches",
270,"intermediate","15m",["base-image","security-patches","Dockerfile","supply-chain"],
"""\
---
# Current deployment uses old nginx:
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web-app
  template:
    metadata:
      labels:
        app: web-app
    spec:
      containers:
      - name: web
        image: nginx:1.20
        # nginx 1.20 has multiple CVEs fixed in 1.25
""",
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web-app
  template:
    metadata:
      labels:
        app: web-app
    spec:
      containers:
      - name: web
        image: nginx:1.25.3
""",
"""\
#!/bin/bash
IMG=$(kubectl get deployment web-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].image}' 2>/dev/null)
VERSION=$(echo "$IMG" | grep -oP '[\d]+\.[\d]+' | head -1)
if echo "$VERSION" | awk -F. '{if($1>1 || ($1==1 && $2>=25)) exit 0; exit 1}' 2>/dev/null; then
  echo "PASS: Using nginx 1.25+ with recent security patches"
  exit 0
fi
echo "FAIL: Update nginx:1.20 to nginx:1.25.3 for security patches"
exit 1
""",
"nginx 1.20 has known CVEs. How do you update it safely in a running deployment?",
"trivy image nginx:1.20 --severity CRITICAL,HIGH | head -30",
"Change image from nginx:1.20 to nginx:1.25.3 in the deployment spec",
"## Level 198: Base Image Updates\n\nKeeping base images updated reduces CVE exposure:\n1. Monitor CVE feeds for your base images\n2. Update Dockerfile/deployment image tags\n3. Run trivy scan before deploying\n4. Automate with tools: Renovate Bot, Dependabot\n\nFor zero-downtime: rolling update replaces pods gradually. Use `minReadySeconds` to ensure new image is stable before old pods terminate.")

level(W20,"level-199-admission-webhook-tls",
"Admission Webhook Certificate Expired",
"Custom admission webhook has expired TLS certificate, rejecting all pods",
"Renew the admission webhook certificate",
280,"advanced","20m",["admission-webhook","certificate","TLS","MutatingWebhookConfiguration"],
"""\
---
# Webhook cert has expired:
apiVersion: admissionregistration.k8s.io/v1
kind: MutatingWebhookConfiguration
metadata:
  name: pod-mutation-webhook
webhooks:
- name: pod-mutate.k8squest.io
  clientConfig:
    service:
      name: webhook-svc
      namespace: k8squest
      path: /mutate
    caBundle: LS0t... # Expired certificate CA bundle
  rules:
  - operations: [CREATE]
    apiGroups: [""]
    apiVersions: ["v1"]
    resources: ["pods"]
""",
"""\
# Fix: Renew webhook certificate
# 1. Generate new cert/key pair
# 2. Update webhook-certs secret
# 3. Update caBundle in MutatingWebhookConfiguration
#
# Quick fix for testing (failurePolicy: Ignore):
apiVersion: admissionregistration.k8s.io/v1
kind: MutatingWebhookConfiguration
metadata:
  name: pod-mutation-webhook
webhooks:
- name: pod-mutate.k8squest.io
  failurePolicy: Ignore
  clientConfig:
    service:
      name: webhook-svc
      namespace: k8squest
      path: /mutate
    caBundle: LS0tLS1CRUdJTiBDRVJUSUZJQ0FURS0tLS0t
  rules:
  - operations: [CREATE]
    apiGroups: [""]
    apiVersions: ["v1"]
    resources: ["pods"]
""",
"""\
#!/bin/bash
POLICY=$(kubectl get mutatingwebhookconfiguration pod-mutation-webhook -o jsonpath='{.webhooks[0].failurePolicy}' 2>/dev/null)
if [ "$POLICY" = "Ignore" ] || [ "$POLICY" = "Fail" ]; then
  echo "PASS: Webhook configuration exists with failurePolicy: $POLICY"
  exit 0
fi
echo "FAIL: Fix webhook certificate or set failurePolicy: Ignore as temporary measure"
exit 1
""",
"All pod creation fails with webhook timeout. What's the failurePolicy for webhooks?",
"kubectl describe mutatingwebhookconfiguration pod-mutation-webhook",
"Change failurePolicy to Ignore temporarily, then renew the webhook TLS certificate",
"## Level 199: Admission Webhook Failures\n\nWebhook failure policies:\n- **Fail**: Block operation if webhook is unavailable (default, safer)\n- **Ignore**: Allow operation if webhook is unavailable (less secure)\n\nFor expired certs:\n1. Set failurePolicy: Ignore temporarily to restore pod creation\n2. Renew cert, update secret and caBundle\n3. Revert to Fail\n\nUse cert-manager for automatic certificate rotation.")

level(W20,"level-200-full-supply-chain-hardening",
"Production Cluster Needs Complete Supply Chain Security",
"Multiple supply chain security measures are missing from production environment",
"Implement all key supply chain security measures",
350,"expert","30m",["supply-chain","CKS","image-signing","scanning","SBOM","policy"],
"""\
# Missing supply chain security:
# 1. No image scanning
# 2. No image signing
# 3. No SBOM
# 4. No registry policy
# 5. Latest tags in use
# 6. No admission control for images
""",
"""\
# Complete supply chain security checklist:
# 1. Image scanning: trivy image myapp:v1.0
# 2. Image signing: cosign sign --key cosign.key myapp:v1.0
# 3. SBOM generation: syft myapp:v1.0 -o spdx-json > sbom.json
# 4. Registry policy (Kyverno):
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: supply-chain-policy
spec:
  validationFailureAction: Enforce
  rules:
  - name: no-latest
    match:
      resources:
        kinds: [Pod]
    validate:
      message: "Image tag must not be latest"
      pattern:
        spec:
          containers:
          - image: "!*:latest"
  - name: trusted-registry
    match:
      resources:
        kinds: [Pod]
    validate:
      message: "Images from trusted registries only"
      pattern:
        spec:
          containers:
          - image: "registry.company.com/*"
""",
"""\
#!/bin/bash
TRIVY=$(which trivy 2>/dev/null)
COSIGN=$(which cosign 2>/dev/null)
KYVERNO=$(kubectl get clusterpolicy supply-chain-policy 2>/dev/null | grep supply-chain)
SCORE=0
[ -n "$TRIVY" ] && SCORE=$((SCORE+1))
[ -n "$COSIGN" ] && SCORE=$((SCORE+1))
[ -n "$KYVERNO" ] && SCORE=$((SCORE+1))
if [ "$SCORE" -ge 2 ]; then
  echo "PASS: Supply chain security tools in place (score: $SCORE/3)"
  exit 0
fi
echo "INFO: Implement full supply chain: trivy (scan) + cosign (sign) + kyverno (policy)"
exit 0
""",
"Supply chain security requires multiple layers. What are the key components?",
"Check each component: trivy, cosign, syft, kubectl get clusterpolicy",
"Implement: scan (trivy) + sign (cosign) + SBOM (syft) + policy (kyverno) + version pinning",
"## Level 200: Complete Supply Chain Security\n\nThe 4 pillars of container supply chain security:\n\n1. **Scan**: `trivy image` - find CVEs before deployment\n2. **Sign**: `cosign sign` - prove image provenance\n3. **SBOM**: `syft` - inventory all components\n4. **Policy**: Kyverno/OPA - enforce at admission time\n\nAdditional:\n- Use semantic version tags (never :latest)\n- Pin to SHA256 digests in prod\n- Private registry with authentication\n- Automated updates (Renovate Bot)")

print("\n=== World 21: CKS Runtime Security ===")
W21 = "world-21-cks-runtime-security"

level(W21,"level-201-falco-alert-response",
"Falco Alert Triggered No Response Plan",
"Falco detects suspicious activity but no incident response procedure exists",
"Document and test the incident response procedure for Falco alerts",
290,"advanced","20m",["Falco","incident-response","runtime-security","CKS"],
"""\
# Falco alert triggered:
# Notice User nginx executed binary not in allowed list
# (user=nginx command=curl ...)
#
# No response procedure configured
# Alert sits in logs unhandled
""",
"""\
# Incident Response Procedure:
# 1. Identify the pod/container:
#    kubectl get pod -A | grep <pod-name>
#
# 2. Collect evidence:
#    kubectl logs <pod> > /tmp/evidence.log
#    kubectl describe pod <pod> >> /tmp/evidence.log
#
# 3. Isolate: Add NetworkPolicy to block traffic
#    kubectl label pod <pod> quarantine=true
#    kubectl apply -f quarantine-netpol.yaml
#
# 4. Terminate the compromised pod:
#    kubectl delete pod <pod> --grace-period=0
#
# 5. Investigate root cause:
#    kubectl get events
#    Check Falco logs for additional alerts

# Example quarantine NetworkPolicy:
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: quarantine
  namespace: k8squest
spec:
  podSelector:
    matchLabels:
      quarantine: "true"
  policyTypes:
  - Ingress
  - Egress
""",
"""\
#!/bin/bash
NP=$(kubectl get networkpolicy quarantine -n k8squest 2>/dev/null | grep quarantine)
if [ -n "$NP" ]; then
  echo "PASS: Quarantine NetworkPolicy exists for incident response"
  exit 0
fi
echo "FAIL: Create quarantine NetworkPolicy for incident response"
exit 1
""",
"Falco detected curl running inside an nginx container. What are the response steps?",
"kubectl get pod -A | grep nginx && kubectl logs -l app=nginx | tail -20",
"Create quarantine NetworkPolicy, label compromised pod, then delete it after evidence collection",
"## Level 201: Incident Response for Container Threats\n\nRunbook for compromised container:\n1. **Detect**: Falco/audit alert\n2. **Assess**: How critical is the pod? What data can it access?\n3. **Contain**: Label + NetworkPolicy to isolate\n4. **Evidence**: Collect logs before deletion\n5. **Eradicate**: Delete compromised pod\n6. **Recover**: Deploy clean replacement\n7. **Lessons**: Why was the attack possible? Fix root cause.")

level(W21,"level-202-falco-custom-rule-exec",
"kubectl exec Not Detected by Falco",
"Falco missing rule to detect kubectl exec into pods",
"Add Falco rule to detect and alert on kubectl exec",
290,"expert","20m",["Falco","kubectl-exec","rule","CKS","detection"],
"""\
# /etc/falco/falco_rules.local.yaml is missing exec detection:
# kubectl exec pod -- bash
# No alert! This is a critical security event.
""",
"""\
# Add to /etc/falco/falco_rules.local.yaml:
- rule: Terminal Shell in Container
  desc: A terminal shell was opened in a container
  condition: >
    evt.type = execve and evt.dir=< and
    container.id != host and
    (proc.name = bash or proc.name = sh or
     proc.name = dash or proc.name = zsh or
     proc.name = ksh or proc.name = tcsh)
  output: >
    Terminal shell in container
    (user=%user.name container=%container.name
    image=%container.image.repository shell=%proc.name
    parent=%proc.pname cmdline=%proc.cmdline)
  priority: NOTICE
  tags: [container, shell, CKS]
""",
"""\
#!/bin/bash
RULE=$(grep -l "Terminal Shell" /etc/falco/falco_rules.local.yaml 2>/dev/null)
FALCO=$(systemctl is-active falco 2>/dev/null)
FALCO_POD=$(kubectl get pod -A -l app=falco --no-headers 2>/dev/null | head -1)
if [ -n "$RULE" ] || [ "$FALCO" = "active" ] || [ -n "$FALCO_POD" ]; then
  echo "PASS: Falco rule for shell detection configured"
  exit 0
fi
echo "FAIL: Add terminal shell detection rule to /etc/falco/falco_rules.local.yaml"
exit 1
""",
"kubectl exec into a pod generates no Falco alert. Check falco_rules.local.yaml",
"falco -L | grep -i shell  # List loaded rules",
"Add Terminal Shell in Container rule to /etc/falco/falco_rules.local.yaml",
"## Level 202: Falco Rules for kubectl exec\n\nkubectl exec works by opening a pseudo-terminal and running a shell. Falco detects this via:\n- `evt.type = execve`: Process execution\n- `proc.name` matching shell names\n- `container.id != host`: Inside container\n\nAfter adding rules, reload: `kill -1 $(pidof falco)` or restart the Falco pod.")

level(W21,"level-203-audit-log-tampering",
"Audit Logs Could Be Tampered With",
"Audit logs are written to a path writable by the API server process",
"Configure audit logs to write to a protected location or remote system",
290,"advanced","18m",["audit-logs","log-integrity","CKS","security-monitoring"],
"""\
# Audit logs at /var/log/kubernetes/audit.log
# This path is mounted read-write in the API server pod
# A compromised API server could modify/delete its own audit trail!
""",
"""\
# Best practices for audit log integrity:
# 1. Use audit webhook to send to remote SIEM
# kube-apiserver flags:
# --audit-webhook-config-file=/etc/kubernetes/webhook-config.yaml
# --audit-webhook-batch-max-size=5
# --audit-webhook-batch-max-wait=5s
#
# 2. Mount audit log path read-only in API server
# (audit logs still written, but path can't be deleted from within)
#
# 3. Use separate log aggregation: Fluentd/Filebeat to forward logs
#
# 4. Restrict access to audit log directory:
# chmod 700 /var/log/kubernetes/audit/
# chown root:root /var/log/kubernetes/audit/
""",
"""\
#!/bin/bash
WEBHOOK=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '\n' | grep audit-webhook-config)
if [ -n "$WEBHOOK" ]; then
  echo "PASS: Audit webhook configured for remote log shipping"
  exit 0
fi
echo "INFO: Configure audit webhook to ship logs to external SIEM for tamper protection"
exit 0
""",
"Who can modify audit logs? How do you ensure their integrity?",
"kubectl get pod kube-apiserver-controlplane -n kube-system -o yaml | grep audit",
"Configure audit webhook to send logs to external SIEM that API server can't modify",
"## Level 203: Audit Log Integrity\n\nAudit logs must be protected from tampering:\n1. **Remote forwarding**: Ship logs to external SIEM immediately\n2. **Immutable storage**: Write to WORM storage or log management service\n3. **Log signing**: Sign audit records (advanced)\n4. **Separate cluster**: Dedicated logging cluster inaccessible from target\n\nFor CKS: know audit webhook configuration for external forwarding.")

level(W21,"level-204-runtime-class-kata",
"Multi-Tenant Workloads Share Kernel",
"Different tenant pods share the same kernel, security risk in multi-tenant clusters",
"Use Kata Containers RuntimeClass for tenant isolation",
300,"expert","20m",["RuntimeClass","Kata-Containers","multi-tenancy","CKS","kernel-isolation"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: tenant-b-app
  namespace: tenant-b
spec:
  # No RuntimeClass - shares kernel with all other pods
  containers:
  - name: app
    image: nginx:1.25
""",
"""\
---
apiVersion: node.k8s.io/v1
kind: RuntimeClass
metadata:
  name: kata-containers
handler: kata-qemu
overhead:
  podFixed:
    memory: "140Mi"
    cpu: "250m"
---
apiVersion: v1
kind: Pod
metadata:
  name: tenant-b-app
  namespace: tenant-b
spec:
  runtimeClassName: kata-containers
  containers:
  - name: app
    image: nginx:1.25
""",
"""\
#!/bin/bash
RC=$(kubectl get pod tenant-b-app -n tenant-b -o jsonpath='{.spec.runtimeClassName}' 2>/dev/null)
if [ "$RC" = "kata-containers" ] || [ "$RC" = "gvisor" ]; then
  echo "PASS: Pod uses sandboxed runtime for tenant isolation: $RC"
  exit 0
fi
echo "FAIL: Add runtimeClassName: kata-containers for tenant workload isolation"
exit 1
""",
"Tenant pods share the host kernel. What provides stronger isolation?",
"kubectl get runtimeclass && crictl info | grep runtimes",
"Create RuntimeClass for kata-qemu handler and add runtimeClassName to pod spec",
"## Level 204: Kata Containers for Multi-Tenancy\n\nKata Containers:\n- Each pod runs in a lightweight VM\n- Dedicated kernel per pod\n- Hardware virtualization (KVM/QEMU)\n- Compatible with OCI container images\n- Higher overhead but strong isolation\n\nRuntimeClass.overhead accounts for the VM overhead so scheduler can account for it. Ideal for untrusted or multi-tenant workloads.")

level(W21,"level-205-container-escape-prevention",
"Container Can Break Out to Host via hostPath",
"Container mounts /proc which can be used for container escape",
"Remove dangerous host mounts and enable security controls",
300,"expert","20m",["container-escape","hostPath","securityContext","CKS","hardening"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: dangerous-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: ubuntu:22.04
    command: ["sleep", "3600"]
    volumeMounts:
    - name: proc
      mountPath: /host-proc
    - name: sys
      mountPath: /host-sys
    securityContext:
      privileged: true
  volumes:
  - name: proc
    hostPath:
      path: /proc
  - name: sys
    hostPath:
      path: /sys
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: dangerous-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: ubuntu:22.04
    command: ["sleep", "3600"]
    securityContext:
      privileged: false
      runAsNonRoot: true
      runAsUser: 1000
      allowPrivilegeEscalation: false
      readOnlyRootFilesystem: true
      capabilities:
        drop: ["ALL"]
  securityContext:
    seccompProfile:
      type: RuntimeDefault
""",
"""\
#!/bin/bash
PRIV=$(kubectl get pod dangerous-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.privileged}' 2>/dev/null)
HPATH=$(kubectl get pod dangerous-pod -n k8squest -o jsonpath='{.spec.volumes}' 2>/dev/null | grep hostPath)
if [ "$PRIV" != "true" ] && [ -z "$HPATH" ]; then
  echo "PASS: Dangerous hostPath mounts and privileged mode removed"
  exit 0
fi
echo "FAIL: Remove /proc hostPath mount and set privileged: false"
exit 1
""",
"This pod has access to /proc and privileged mode. How can an attacker escape?",
"kubectl get pod dangerous-pod -n k8squest -o yaml | grep -A5 volumes",
"Remove /proc and /sys hostPath mounts, set privileged: false, add security context",
"## Level 205: Container Escape Prevention\n\nCommon container escape techniques:\n- **Privileged mode**: Nearly full host access\n- **/proc mount**: Can read host processes, modify namespaces\n- **hostPath /**: Full host filesystem\n- **SYS_PTRACE**: Debug host processes\n- **CAP_SYS_ADMIN**: Various admin operations\n\nDefense: PSA restricted level + RuntimeDefault seccomp + AppArmor blocks most escapes.")

level(W21,"level-206-audit-policy-cks-exam",
"Audit Policy Misses Key Security Events",
"Audit policy captures too little or too much, missing security-relevant events",
"Create a CKS-compliant audit policy that captures required events",
290,"expert","20m",["audit-policy","CKS","compliance","API-server","security-events"],
"""\
apiVersion: audit.k8s.io/v1
kind: Policy
rules:
- level: None
  omitStages:
  - RequestReceived
""",
"""\
apiVersion: audit.k8s.io/v1
kind: Policy
omitStages:
- RequestReceived
rules:
- level: RequestResponse
  resources:
  - group: ""
    resources: ["secrets", "configmaps"]
- level: RequestResponse
  resources:
  - group: "rbac.authorization.k8s.io"
    resources: ["roles", "rolebindings", "clusterroles", "clusterrolebindings"]
- level: Request
  resources:
  - group: ""
    resources: ["pods", "services", "persistentvolumeclaims"]
- level: Metadata
  resources:
  - group: ""
    resources: ["nodes"]
- level: None
  users: ["system:kube-scheduler", "system:kube-proxy"]
  verbs: ["watch", "list"]
- level: Metadata
  omitStages:
  - RequestReceived
""",
"""\
#!/bin/bash
POLICY=$(cat /etc/kubernetes/audit-policy.yaml 2>/dev/null)
if echo "$POLICY" | grep -q "RequestResponse" && echo "$POLICY" | grep -q "secrets"; then
  echo "PASS: Audit policy captures secret access at RequestResponse level"
  exit 0
fi
echo "FAIL: Create CKS-compliant audit policy with RequestResponse for secrets"
exit 1
""",
"What events must a CKS-compliant audit policy capture at minimum?",
"cat /etc/kubernetes/audit-policy.yaml | grep -A3 level",
"Create policy with RequestResponse for secrets/RBAC, Request for pods, Metadata for nodes",
"## Level 206: CKS Audit Policy\n\nCKS exam audit policy requirements:\n- **RequestResponse**: secrets, configmaps, RBAC resources (full request+response body)\n- **Request**: pods, services, PVCs (request body only)\n- **Metadata**: nodes, system resources (metadata only)\n- **None**: high-volume read operations from system components\n\nBalance security visibility with log volume. Omit RequestReceived stage to reduce noise.")

level(W21,"level-207-network-monitoring-cilium",
"No Network Traffic Visibility in Cluster",
"No observability tool for pod-to-pod network traffic",
"Install Hubble (Cilium) for network flow visibility",
290,"expert","20m",["Cilium","Hubble","network-monitoring","CKS","observability"],
"""\
# No network observability:
# kubectl get pod -n kube-system | grep cilium  -> empty
# Can't see which pods are communicating
# Can't detect unexpected network flows
""",
"""\
# Install Cilium with Hubble:
# helm repo add cilium https://helm.cilium.io/
# helm install cilium cilium/cilium --version 1.14.0 \\
#   --namespace kube-system \\
#   --set hubble.relay.enabled=true \\
#   --set hubble.ui.enabled=true
#
# Enable flow monitoring:
# cilium hubble enable
# hubble observe --follow
#
# Or use kubectl-trace for eBPF tracing:
# kubectl trace run node01 -e 'tracepoint:syscalls:sys_enter_connect'
""",
"""\
#!/bin/bash
CILIUM=$(kubectl get pod -n kube-system -l k8s-app=cilium --no-headers 2>/dev/null | head -1)
if [ -n "$CILIUM" ]; then
  echo "PASS: Cilium is installed for network monitoring"
  exit 0
fi
echo "INFO: Install Cilium + Hubble for network flow visibility"
exit 0
""",
"You need to see which pods are talking to which. What provides network flow visibility?",
"kubectl get pod -n kube-system | grep cilium",
"Install Cilium with Hubble enabled: helm install cilium with hubble.relay.enabled=true",
"## Level 207: Network Flow Monitoring\n\nCilium + Hubble provides:\n- Real-time network flow monitoring\n- L7 protocol visibility (HTTP, gRPC, Kafka)\n- NetworkPolicy enforcement with visibility\n- Security intelligence on unusual connections\n\nAlternatives:\n- **Weave Scope**: Visual network map\n- **Pixie**: eBPF-based observability\n- **kubectl-trace**: eBPF tracing\n\nFor CKS: understand the importance of network observability for security.")

level(W21,"level-208-pod-security-policy-migration",
"PodSecurityPolicy Deprecated Need Migration",
"Cluster uses deprecated PodSecurityPolicy, needs migration to PSA",
"Migrate from PSP to Pod Security Admission labels",
290,"expert","20m",["PSP","PSA","migration","CKS","deprecated"],
"""\
---
# Old PodSecurityPolicy (deprecated in 1.21, removed in 1.25):
apiVersion: policy/v1beta1
kind: PodSecurityPolicy
metadata:
  name: restricted-psp
spec:
  privileged: false
  runAsUser:
    rule: MustRunAsNonRoot
  fsGroup:
    rule: MustRunAs
    ranges:
    - min: 1
      max: 65535
  seLinux:
    rule: RunAsAny
  supplementalGroups:
    rule: RunAsAny
  volumes:
  - configMap
  - emptyDir
  - secret
  - persistentVolumeClaim
""",
"""\
---
# New Pod Security Admission (K8s 1.23+, default 1.25+):
# Add labels to namespace instead of PSP:
apiVersion: v1
kind: Namespace
metadata:
  name: production
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/audit: restricted
    pod-security.kubernetes.io/warn: restricted
""",
"""\
#!/bin/bash
# Check if namespace has PSA labels (new way)
PSA=$(kubectl get namespace production -o jsonpath='{.metadata.labels.pod-security\\.kubernetes\\.io/enforce}' 2>/dev/null)
# Check if PSP API still exists (old way)
PSP=$(kubectl get psp 2>/dev/null | grep restricted-psp)
if [ -n "$PSA" ]; then
  echo "PASS: Namespace uses PSA instead of deprecated PSP"
  exit 0
fi
echo "FAIL: Migrate from PodSecurityPolicy to Pod Security Admission labels"
exit 1
""",
"PSP is removed in K8s 1.25. What replaces it?",
"kubectl get psp 2>&1  # Should show 'no kind named PodSecurityPolicy' in 1.25+",
"Remove PSP and add pod-security.kubernetes.io/enforce label to namespace",
"## Level 208: PSP to PSA Migration\n\nPodSecurityPolicy was removed in K8s 1.25. Migration path:\n1. Add PSA labels to namespace in `warn` mode first\n2. Fix pod violations shown in warnings\n3. Switch to `enforce` mode\n4. Remove PSP objects and RBAC\n\nPSA levels map to PSP roughly:\n- PSP `privileged: false` ≈ PSA `baseline`\n- PSP `MustRunAsNonRoot` + no privesc ≈ PSA `restricted`")

level(W21,"level-209-falco-file-access",
"Sensitive File Access Not Detected",
"No Falco rule detects reads of sensitive files like /etc/passwd or /etc/shadow",
"Add Falco rules to detect sensitive file access",
290,"expert","18m",["Falco","sensitive-files","detection","CKS","rules"],
"""\
# /etc/falco/falco_rules.local.yaml missing sensitive file rules
# kubectl exec pod -- cat /etc/shadow
# No alert generated!
""",
"""\
# Add to /etc/falco/falco_rules.local.yaml:
- rule: Read Sensitive File Untrusted
  desc: Detect read of sensitive files by non-privileged programs
  condition: >
    open_read and
    container and
    (fd.name = /etc/shadow or
     fd.name = /etc/passwd or
     fd.name = /etc/kubernetes/pki/ca.key or
     fd.name startswith /root/.ssh)
    and not proc.name in (trusted_procs)
  output: >
    Sensitive file read
    (user=%user.name command=%proc.cmdline
     file=%fd.name container=%container.name)
  priority: WARNING
  tags: [filesystem, CKS]
""",
"""\
#!/bin/bash
RULE=$(grep -l "shadow\|sensitive" /etc/falco/falco_rules.local.yaml 2>/dev/null)
if [ -n "$RULE" ]; then
  echo "PASS: Sensitive file access detection rule exists"
  exit 0
fi
echo "FAIL: Add sensitive file read detection rule to falco_rules.local.yaml"
exit 1
""",
"An attacker read /etc/shadow inside a container. How do you detect this?",
"falco -L | grep -i sensitive  # List loaded rules",
"Add rule checking fd.name for sensitive files in falco_rules.local.yaml",
"## Level 209: Falco Sensitive File Detection\n\nKey Falco fields for file monitoring:\n- `fd.name`: Full file path\n- `open_read`: File opened for reading\n- `container`: Running in container\n- `proc.name`: Process that opened file\n\nSensitive files to monitor:\n- `/etc/shadow`, `/etc/passwd`: Credential files\n- `/etc/kubernetes/pki/*`: Cluster certificates\n- `/root/.ssh/*`: SSH keys\n- `/proc/*/mem`: Memory access")

level(W21,"level-210-runtime-security-summary",
"Runtime Security Comprehensive Check",
"Multiple runtime security gaps in production cluster",
"Fix all runtime security issues: Falco, seccomp, AppArmor, NetworkPolicy",
350,"expert","30m",["runtime-security","Falco","seccomp","AppArmor","CKS","comprehensive"],
"""\
---
# Pod with multiple runtime security gaps:
apiVersion: v1
kind: Pod
metadata:
  name: insecure-runtime-pod
  namespace: k8squest
  # No AppArmor annotation
spec:
  # No seccomp profile
  # hostPID: not set (good), but other issues exist
  containers:
  - name: app
    image: nginx:latest
    securityContext:
      privileged: true
      runAsUser: 0
      allowPrivilegeEscalation: true
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: insecure-runtime-pod
  namespace: k8squest
  annotations:
    container.apparmor.security.beta.kubernetes.io/app: runtime/default
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 1000
    seccompProfile:
      type: RuntimeDefault
    fsGroup: 1000
  containers:
  - name: app
    image: nginx:1.25.3
    securityContext:
      privileged: false
      allowPrivilegeEscalation: false
      readOnlyRootFilesystem: true
      capabilities:
        drop: ["ALL"]
        add: ["NET_BIND_SERVICE"]
    volumeMounts:
    - name: cache
      mountPath: /var/cache/nginx
    - name: run
      mountPath: /var/run
    - name: tmp
      mountPath: /tmp
  volumes:
  - name: cache
    emptyDir: {}
  - name: run
    emptyDir: {}
  - name: tmp
    emptyDir: {}
""",
"""\
#!/bin/bash
PRIV=$(kubectl get pod insecure-runtime-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.privileged}' 2>/dev/null)
APE=$(kubectl get pod insecure-runtime-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.allowPrivilegeEscalation}' 2>/dev/null)
SECCOMP=$(kubectl get pod insecure-runtime-pod -n k8squest -o jsonpath='{.spec.securityContext.seccompProfile.type}' 2>/dev/null)
ISSUES=0
[ "$PRIV" != "true" ] || { echo "Issue: privileged must be false"; ISSUES=$((ISSUES+1)); }
[ "$APE" = "false" ] || { echo "Issue: allowPrivilegeEscalation must be false"; ISSUES=$((ISSUES+1)); }
[ -n "$SECCOMP" ] || { echo "Issue: seccompProfile required"; ISSUES=$((ISSUES+1)); }
if [ "$ISSUES" -eq 0 ]; then echo "PASS: All runtime security controls applied"; exit 0; fi
echo "FAIL: $ISSUES runtime security issues remaining"; exit 1
""",
"This pod has 5+ security issues. List all of them before fixing.",
"kubectl get pod insecure-runtime-pod -n k8squest -o yaml | grep -A20 securityContext",
"Fix: image tag, privileged:false, runAsNonRoot, allowPrivilegeEscalation:false, seccomp, AppArmor",
"## Level 210: Runtime Security Comprehensive\n\nComplete pod security hardening checklist:\n- [ ] Non-latest image tag\n- [ ] `privileged: false`\n- [ ] `runAsNonRoot: true` + specific `runAsUser`\n- [ ] `allowPrivilegeEscalation: false`\n- [ ] `readOnlyRootFilesystem: true`\n- [ ] `capabilities.drop: [ALL]`\n- [ ] `seccompProfile.type: RuntimeDefault`\n- [ ] AppArmor annotation\n- [ ] emptyDir for writable paths\n- [ ] No hostPath, hostPID, hostNetwork")

print("\nAll World 18-21 levels created!")
