# run_flow

**Entry point:** `run.run`
**Modules involved:** [canonical_json](../modules/canonical_json.md), [checkout](../modules/checkout.md), [publication_impact](../modules/publication_impact.md), [run](../modules/run.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `checkout.verified_checkout`
2. `checkout.verified_target`
3. `checkout.accepted_inputs`
4. `publication_impact.read_publication_document`
5. `publication_impact.read_publication_document`
6. `checkout.verified_checkout`
7. `checkout.verified_target`
8. `canonical_json.sha256_digest`

## Touches

- [canonical_json](../modules/canonical_json.md)
- [checkout](../modules/checkout.md)
- [publication_impact](../modules/publication_impact.md)
- [run](../modules/run.md)

## Behavior

This workflow starts at `run.run`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
