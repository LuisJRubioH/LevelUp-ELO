# Encargo 07: the published demand tags invalidate the original checker

Review date: 2026-12-11. Reproduced on main commit `430535582b7d691e2e60700219236bb42d3690b2`.
Reported by the constructor for the planner; no checker, catalogue, bank or application change is included.

## Finding

After [PR #249](https://github.com/LuisJRubioH/LevelUp-ELO/pull/249) published the agreed demand tags, `inherited()` in `Implementacion/encargos/check_encargo_07.py:30` excludes every tagged item. Its expected roster becomes empty. The original final checker consequently rejects all 204 valid rows in `demanda_existentes.json` as items that are not inherited.

This is a verification regression after publication, not evidence that the agreed classifications are wrong. The closed checker was left unchanged, as required by the constructor instructions.

## Reproduction

From the repository root:

```powershell
python -I -X utf8 Implementacion/encargos/check_encargo_07.py --final
```

Observed exit code: **1**. First error and final line:

```text
demanda_existentes.json #1: 'trig1' de 'trigonometria' no es un ítem heredado
204 errores
```

Checker SHA-256, computed from its Git blob rather than Windows checkout line endings: `e5408396f2aa6b13d8e6eb7421d7f94d1b11363ad7385600d5f09a1768b7a696`.

## Independent data check

The canonical sidecar contains **204 distinct live (bank, id) pairs**. Each pair exists in its bank, follows bank order, has the matching topic, has no unresolved doubt, and carries exactly the agreed demand tag. All 204 comparisons passed:

- Routine: 183.
- Modeling: 20.
- Argumentation: 1.
- Interpretation: 0.

The original checkers 06, 08, 09 and 03 and all six then-existing bank generators passed during the earlier read-only review on `e8acd3f6cd15376c726f9e6f9af4e56744c8b825`. This report does not claim those checks or the full application suite were rerun on the newer base; the encargo-07 reproduction and the 204-row data audit above were rerun on `430535582b7d691e2e60700219236bb42d3690b2`.

## Planner follow-up

Identify inherited items from a stable original-source roster rather than the absence of demand tags. Keep validation of completeness, order, topic, duplicates and doubts, and verify agreement with the published tags. Do not fix the symptom by deleting sidecar rows or removing the bank's correct tags.

Acceptance: the original final checker passes for the accepted 204-row sidecar after publication; incomplete, duplicated, unknown or mismatched rows still fail. Implementation and tests belong to the planner because the constructor must not edit `Implementacion/encargos/` or `tests/`.

## Delivery reconciliation

The planner already completed and merged encargo 06 ([#247](https://github.com/LuisJRubioH/LevelUp-ELO/pull/247)), encargo 08/09 ([#248](https://github.com/LuisJRubioH/LevelUp-ELO/pull/248)) and demand publication ([#249](https://github.com/LuisJRubioH/LevelUp-ELO/pull/249)). `REVISION_ENTREGA_7.md` also records a second reading of the 58 planner-authored keys.

The constructor's separate 58-question/26-figure draft remains local and uncommitted on `codex/008-constructor-quality`; it is superseded and will not be submitted over the planner's accepted sources. The original review evidence was mistakenly linked only as a local artifact. This tracked report publishes the finding so the planner can access it from GitHub.
