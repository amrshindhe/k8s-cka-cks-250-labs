## Level 197: Git Secret Exposure

If secrets are in Git, assume they're compromised:
1. **Rotate immediately**: Change passwords, revoke API keys
2. **Clean history**: Use git-filter-repo or BFG Repo Cleaner
3. **Force push**: Overwrite remote history (coordinate with team)

Prevent future exposure:
- Pre-commit hooks: gitleaks, detect-secrets
- Never store secrets in code
- Use External Secrets Operator + Vault