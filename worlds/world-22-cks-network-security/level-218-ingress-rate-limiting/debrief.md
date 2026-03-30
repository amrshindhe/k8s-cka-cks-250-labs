## Level 218: Ingress Rate Limiting

nginx ingress rate limiting annotations:
- `limit-rps`: Requests per second per IP
- `limit-connections`: Concurrent connections per IP
- `limit-rpm`: Requests per minute
- `limit-req-status-code`: HTTP status code when limited (default 503, use 429)

For advanced rate limiting: use NGINX ModSecurity WAF or external rate limiters (Kong, Envoy, Traefik).