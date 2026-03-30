## Level 236: Custom Resource Definitions

CRDs extend the Kubernetes API:
- Define new resource types with schema validation
- Store custom resources in etcd
- Query with kubectl like built-in resources

CRD vs ConfigMap:
- CRD: Type-safe, versioned, schema validated, discoverable
- ConfigMap: Generic key-value, no validation

For custom controllers: combine CRD + controller (Operator pattern) to automate lifecycle management.