## Level 101: DNS Resolution Broken Cluster-Wide

CoreDNS is the cluster DNS server. Its Corefile configures: which zones it serves, upstream resolvers (forward), caching, and health checks. A bad upstream IP causes all external DNS lookups to fail. After editing the ConfigMap, CoreDNS reloads automatically due to the `reload` plugin.