## Level 198: Base Image Updates

Keeping base images updated reduces CVE exposure:
1. Monitor CVE feeds for your base images
2. Update Dockerfile/deployment image tags
3. Run trivy scan before deploying
4. Automate with tools: Renovate Bot, Dependabot

For zero-downtime: rolling update replaces pods gradually. Use `minReadySeconds` to ensure new image is stable before old pods terminate.