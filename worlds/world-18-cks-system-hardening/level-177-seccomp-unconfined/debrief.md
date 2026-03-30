## Level 177: Unconfined Seccomp

`type: Unconfined` explicitly disables all syscall filtering. This is WORSE than having no seccomp config because it actively removes protections that the container runtime might apply by default. Always use at minimum `RuntimeDefault`, which blocks ~300 dangerous syscalls while allowing normal container operation.