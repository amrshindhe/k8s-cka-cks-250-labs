## Level 108: Node NotReady - Kubelet Down

Kubelet is the primary agent on each node. If it stops:
1. Node goes NotReady after ~40 seconds
2. Existing pods continue running but aren't monitored
3. No new pods can be scheduled

Diagnose: `systemctl status kubelet` on the node. Fix: `systemctl start kubelet`. Check logs: `journalctl -u kubelet -f`