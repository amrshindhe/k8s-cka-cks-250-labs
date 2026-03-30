## Level 165: Linux Capabilities

Linux capabilities are fine-grained root privileges. Default containers get ~15 capabilities. Security best practice:
1. `drop: [ALL]` - remove all defaults
2. `add: [SPECIFIC_CAP]` - add only what's needed

Common needed caps:
- `NET_BIND_SERVICE`: Bind to ports < 1024
- `NET_ADMIN`: Network configuration
- Nginx only needs `NET_BIND_SERVICE` (port 80)