## Level 124: Named Port Matching

Service targetPort can reference container port by:
1. **Number**: `targetPort: 8080`
2. **Name**: `targetPort: http` (matches container port with name 'http')

If the name doesn't match exactly, the service has no endpoints. Named ports are useful when port numbers change - only update the pod spec, not every service.