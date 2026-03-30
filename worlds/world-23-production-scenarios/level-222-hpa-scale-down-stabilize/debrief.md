## Level 222: HPA Scale-Down Behavior

HPA behavior controls scale velocity:
- `stabilizationWindowSeconds`: Wait period before scaling down (prevents flapping)
- `policies`: Rate limits for scaling
  - `Percent`: Scale by % per period
  - `Pods`: Scale by absolute count per period
- `selectPolicy: Max/Min/Disabled`: Which policy wins

Scale-up should be fast (0s window). Scale-down should be slow (300s window) to avoid removing capacity during brief traffic dips.