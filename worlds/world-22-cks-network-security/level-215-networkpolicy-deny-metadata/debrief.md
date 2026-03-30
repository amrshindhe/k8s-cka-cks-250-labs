## Level 215: Block Cloud Metadata API

169.254.169.254 is the IMDS (Instance Metadata Service) on AWS, GCP, Azure. It provides:
- Cloud IAM credentials
- Instance information
- Bootstrap tokens

SSRF attacks can steal these credentials. Block with NetworkPolicy `except` clause:
```yaml
ipBlock:
  cidr: 0.0.0.0/0
  except: [169.254.169.254/32]
```
Cloud providers also offer IMDSv2 (token-required) as additional protection.