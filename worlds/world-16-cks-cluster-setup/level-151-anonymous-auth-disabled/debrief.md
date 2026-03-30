## Level 151: Anonymous Authentication

With `--anonymous-auth=true`, unauthenticated requests are assigned the user `system:anonymous` in group `system:unauthenticated`. If RBAC isn't properly configured, this can expose cluster information. CIS Benchmark requires `--anonymous-auth=false`. After disabling, health endpoints may need explicit allowlisting.