# Use sequential PR layers and human merges

The loop works one implementation layer at a time, basing each new branch on the last pushed layer, and never merges pull requests. This sacrifices parallel throughput for simpler integration and review; clear work may be consolidated after verification, while unresolved uncertainty remains separately reviewable.
