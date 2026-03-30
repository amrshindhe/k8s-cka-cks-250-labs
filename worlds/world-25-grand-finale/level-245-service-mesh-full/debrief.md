## Level 245: Full Istio Service Mesh

Istio components:
- **istiod**: Control plane (config + certs)
- **Envoy sidecar**: Data plane proxy (auto-injected)

Capabilities:
- **Traffic**: VirtualService, DestinationRule, Gateway
- **Security**: PeerAuthentication (mTLS), AuthorizationPolicy
- **Observability**: Metrics (Prometheus), Traces (Jaeger), Logs

Sidecar injection: triggered by namespace label `istio-injection: enabled`