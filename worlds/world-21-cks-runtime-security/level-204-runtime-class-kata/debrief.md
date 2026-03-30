## Level 204: Kata Containers for Multi-Tenancy

Kata Containers:
- Each pod runs in a lightweight VM
- Dedicated kernel per pod
- Hardware virtualization (KVM/QEMU)
- Compatible with OCI container images
- Higher overhead but strong isolation

RuntimeClass.overhead accounts for the VM overhead so scheduler can account for it. Ideal for untrusted or multi-tenant workloads.