## Level 239: Workload Identity

Cloud providers support keyless authentication:
- **AWS IRSA**: Annotate SA with IAM role ARN. EKS injects temporary credentials via projected token.
- **GKE Workload Identity**: Annotate SA with Google Service Account email.
- **Azure Workload Identity**: OIDC federation with Azure Managed Identity.

Benefits: no static credentials, automatic rotation, fine-grained IAM policies per pod.