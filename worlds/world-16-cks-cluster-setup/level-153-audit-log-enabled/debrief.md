## Level 153: Audit Logging

Kubernetes audit logs record who did what, when. Required flags:
- `--audit-policy-file`: Defines what to log (levels: None/Metadata/Request/RequestResponse)
- `--audit-log-path`: Log file location
- `--audit-log-maxage/maxbackup/maxsize`: Retention config

CIS Benchmark requires audit logging for secrets and admin actions.