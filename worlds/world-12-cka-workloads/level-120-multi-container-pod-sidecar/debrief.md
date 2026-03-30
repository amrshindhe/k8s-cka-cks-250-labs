## Level 120: Process Namespace Sharing

By default, each container in a pod has its own process namespace (PID 1 is the container's main process). With `shareProcessNamespace: true`, all containers share one PID namespace - allowing sidecars to:
- See and signal other containers' processes
- Debug without exec into the main container
- Implement process supervisors