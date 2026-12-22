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
- `exit-code`
- `decision-digest`
- `required-coverage-complete`
- `required-coverage-gaps`
- `advisory-coverage-gaps`
- `findings-count`
- `structural-findings`
- `policy-findings`
- `review-findings`
- `base-debt-findings`
- `writer-disposition`
- `annotations-omitted`
- `presentation-omitted`
- `report-path`
- `artifact-url`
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
- `Bind and analyze drift revisions without a checkout`
- `Retain verified drift JSON`
- `Link the retained report in the job summary`

## Action references

- `actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1`
- `actions/upload-artifact@043fb46d1a93c77aae656e7c1c64a875d1fc6a0a`

## Notes

_Add reviewed operational context here; generated sections are replaced from source observations._
