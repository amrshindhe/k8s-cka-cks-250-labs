## Level 212: HTTPS-Only Ingress

Force HTTPS with nginx ingress:
```yaml
annotations:
  nginx.ingress.kubernetes.io/force-ssl-redirect: "true"
```
With `force-ssl-redirect`, HTTP requests get 308 redirect to HTTPS. Add TLS spec with certificate secret. For strict transport security, also add: `nginx.ingress.kubernetes.io/hsts: "true"`