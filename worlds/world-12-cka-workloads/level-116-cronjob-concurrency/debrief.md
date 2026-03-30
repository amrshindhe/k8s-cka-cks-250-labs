## Level 116: CronJob Concurrency Policies

- **Allow**: Multiple jobs can run simultaneously (default)
- **Forbid**: Skip new job if previous is still running
- **Replace**: Cancel running job and start new one

For long-running jobs, use `Forbid` to prevent pile-up. Use `Replace` when the latest run supersedes the previous one (e.g., cache warming).