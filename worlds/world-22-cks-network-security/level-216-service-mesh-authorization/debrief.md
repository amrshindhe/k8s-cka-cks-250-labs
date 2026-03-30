## Level 216: Istio AuthorizationPolicy

mTLS provides mutual authentication (who are you?). AuthorizationPolicy provides authorization (what can you do?):
```yaml
spec:
  rules:
  - from:
    - source:
        principals: [cluster.local/ns/NS/sa/SA]
    to:
    - operation:
        ports: ["5432"]
```

Principal format: `cluster.local/ns/<namespace>/sa/<serviceaccount>`. Empty `rules` = deny all.