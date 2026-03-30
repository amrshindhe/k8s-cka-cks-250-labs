## Level 202: Falco Rules for kubectl exec

kubectl exec works by opening a pseudo-terminal and running a shell. Falco detects this via:
- `evt.type = execve`: Process execution
- `proc.name` matching shell names
- `container.id != host`: Inside container

After adding rules, reload: `kill -1 $(pidof falco)` or restart the Falco pod.