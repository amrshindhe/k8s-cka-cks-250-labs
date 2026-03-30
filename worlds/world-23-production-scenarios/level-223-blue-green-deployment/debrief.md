## Level 223: Blue-Green Deployment

Blue-green strategy:
1. Blue: current live version
2. Green: new version (deploy alongside blue)
3. Test green thoroughly
4. Switch service selector from blue to green (instant cutover)
5. Keep blue for quick rollback

Pros: instant cutover, easy rollback, full testing before switch
Cons: 2x resources during transition

Cutover: `kubectl patch svc web-svc -p '{"spec":{"selector":{"version":"green"}}}'`