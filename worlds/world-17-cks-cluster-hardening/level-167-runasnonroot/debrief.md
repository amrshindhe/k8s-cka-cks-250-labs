## Level 167: Running as Non-Root

Running as root (UID 0) means:
- Container process has root inside container
- If container breakout occurs, attacker has root on host
- Matches host root in many filesystem operations

`runAsNonRoot: true` rejects containers that would run as root. Always pair with `runAsUser: <non-zero-uid>`. Some images (nginx) require specific configuration to run non-root.