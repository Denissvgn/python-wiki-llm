# github action: action.yml

**Path:** `integrations/wiki-integrity/drift/action.yml`
**Format:** `github_action`

Structural summary only; templates, expressions and referenced files are not evaluated. Read the source for complete configuration.

## Inputs

- `provider-sha`
- `trusted-base-ref`
- `src-dir`
- `wiki-dir`
- `enforcement`

## Outputs

- `decision`
- `reason`
- `event-kind`
- `base-sha`
- `head-sha`
- `head-tree`
- `policy-sha`
- `policy-tree`

## Runtime

- `composite`

## Steps

- `Set up Python 3.13`
- `Bind drift revisions without a checkout`

## Action references

- `actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1`

## Notes

_Add reviewed operational context here; generated sections are replaced from source observations._
