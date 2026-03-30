## Level 186: Image Digest Pinning

Image digests (SHA256) are immutable - cannot be changed after push. Format:
```
nginx@sha256:abc123...
```

Get the digest: `docker inspect <image> | grep RepoDigests`
or: `docker pull <image> && docker images --digests`

For CKS: image digest pinning prevents supply chain attacks where a malicious image replaces a legitimate tag. Especially important for production workloads.