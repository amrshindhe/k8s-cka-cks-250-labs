## Level 231: Multi-Issue Debugging Methodology

Systematic approach to multiple bugs:
1. **Gather symptoms**: Events, pod statuses, service endpoints
2. **Categorize**: Scheduling? Network? Auth? Image?
3. **Independent bugs**: Fix each independently
4. **Test after each fix**: Don't assume all fixes are correct
5. **Verify end-to-end**: Application works after all fixes

This level is representative of CKA exam scenarios where multiple issues exist in one scenario.