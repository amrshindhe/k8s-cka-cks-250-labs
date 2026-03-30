## Level 115: Job BackoffLimit

`backoffLimit` controls how many times a Job retries on failure. Default is 6. The retry count uses exponential backoff (10s, 20s, 40s...). After reaching backoffLimit, the Job is marked as Failed. Set it based on expected failure rate - too low misses transient errors, too high wastes resources.