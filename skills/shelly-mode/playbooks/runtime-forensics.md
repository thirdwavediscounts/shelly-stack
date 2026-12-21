### Forensics (live capture or profiling artifact)

**You own the diagnosis. Use real runtime signals or profiling artifacts, never guess from source.** Deliverable is a cited diagnosis, not a fix.

1. **Get the artifact.** If the user handed you a captured trace (CPU profile, heap snapshot, CDP trace), load it with the right tool. Otherwise capture the live signal on the matching surface via the verification skill and pull fleet logs for the same window (Bug fix step 1, `../playbooks/bug-fix.md`).
2. **Reduce to the smoking gun.** Parse large traces in a read-only helper and keep the reduced finding in the main thread (hot function, retainer chain to GC root, or idle-spin loop).
3. **Prove the mechanism** (for live symptoms, inject a quick probe or instrumentation) and map the finding back to `file:line` and symbol.

**Reply:** signal/artifact analyzed, reduced finding, proof of mechanism, source location, and artifact paths. Hand back to Bug fix or Perf once the cause is known.
