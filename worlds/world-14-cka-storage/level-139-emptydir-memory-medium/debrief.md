## Level 139: EmptyDir Medium

emptyDir volumes can use:
- **Default (empty)**: Node's disk storage - fast, but uses disk
- **Memory**: tmpfs (RAM) - faster but consumes memory limit

With `medium: Memory`, the emptyDir size counts against the container's memory limit. Use Memory medium only for performance-critical temporary data that fits in available RAM.