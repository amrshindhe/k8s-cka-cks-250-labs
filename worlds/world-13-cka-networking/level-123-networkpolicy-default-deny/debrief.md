## Level 123: Default-Deny + Allow Policies

NetworkPolicy is additive - applying a default-deny with empty podSelector blocks ALL pods. You must also add allow policies for each required communication path. Best practice is zero-trust: start with default-deny, then explicitly allow what's needed.