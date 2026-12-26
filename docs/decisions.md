# Local implementation decisions

- v34. Use the user's 02:30 JST cutoff on December 30, matching the final handoff section. The earlier table gives 03:00.
- v34. Select sample positions by integer floor including both endpoints and use the global concatenated order for the 200 external controls. This keeps the selection deterministic.
- v34. Preserve complete scene JSON lines inside two gzip and base64 envelopes to meet the per-file size limit without dropping fields.
- v34. Use the existing layout switch and replace the superseded island rejection assertion with a positive island case and a negative unknown-layout case. Rows retain their original tests.
- v34. Use two consecutive full takes with a near-face cutaway. This exposes the actual end effector without moving the station.
- v34. Refer to the final evidence commit by its branch and unique commit subject in the tracked review. Resolve the full hash in the independent progress ledger after committing to avoid a self-reference.
