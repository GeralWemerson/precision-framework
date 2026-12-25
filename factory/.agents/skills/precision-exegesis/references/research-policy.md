# Research and provenance policy

## Governing principle

Precision research is **vertical first, horizontal before closure**.

Do not trade discriminating depth for indiscriminate breadth. Do not treat the first strong answer as proof that the material scholarly landscape has been adequately explored. A search cycle becomes eligible to close only after both:

1. **discriminating sufficiency** — enough evidence exists to distinguish the live alternatives responsibly; and
2. **academic coverage sufficiency** — the material scholarly alternatives and relevant source families have been explored enough that an undiscovered major line of evidence is unlikely to change the present analysis.

Neither condition requires a numerical quota of sources. Coverage is problem-shaped, not count-shaped.

Search is not synthesis. Register evidence and stop at the authorization gate.

## Search topology

For each material external research question:

1. **Classify the question.** Identify the dominant research function: textual, lexical/semantic, grammatical/syntactic, historical-cultural, literary/rhetorical, intertextual, theological/reception, or scholarly-landscape.
2. **Vertical probe.** Start with the source family most capable of discriminating the issue.
3. **Route sources.** Load `academic-source-architecture.md` and use its functional router as an order of attack, not a whitelist.
4. **Map the scholarly landscape.** Identify materially distinct positions or explanatory families before assuming the space of alternatives is known.
5. **Deepen material alternatives.** Acquire representative high-quality evidence for each material position. Do not spend equal effort on positions already shown to be immaterial.
6. **Snowball selectively.** For central sources, inspect materially relevant references they rely on (backward snowballing) and, when feasible and useful, later scholarship that engages them (forward snowballing).
7. **Search adversarially.** Once one view is provisionally favored, deliberately look for the strongest material objection, contrary evidence, or falsifying path. If this is genuinely inapplicable, record why.
8. **Discriminate.** Identify which evidence actually separates the live alternatives rather than merely repeating one lineage of scholarship.
9. **Coverage gate.** Update the `academic-coverage` record. Material positions may not silently disappear.
10. **Saturation test.** Close only when further research is unlikely to change a material conclusion, or when a documented limitation makes further coverage unavailable.

## Academic coverage rules

### What counts as coverage

Coverage means representation of the **material evidence space**, not accumulation of source count. Five sources descending from the same argument or bibliographic lineage may represent one line of evidence, not five independent confirmations.

A position or source family discovered during search must reach an explicit state before search closure:

- represented with evidence;
- downgraded as non-material with reason;
- left indeterminate with reason; or
- marked unavailable/limited with the attempted route recorded.

### Material alternatives

Do not manufacture controversy. A minority position need not receive equal weight merely because it exists. But when a materially relevant scholarly alternative is discovered, represent it fairly enough to know what evidence it actually claims before adjudication.

### Snowballing trigger

Backward or forward citation chasing is especially warranted when a source:

- is central to a material position;
- makes a historically or textually decisive claim;
- cites a foundational study for the point at issue;
- appears to be repeatedly inherited by later scholarship; or
- exposes a bibliographic branch not yet represented in the coverage map.

Do not snowball every citation mechanically. Follow branches that can materially change the analysis.

### Adversarial search

When a hypothesis becomes provisionally favored before search closure, perform at least one directed attempt to find:

- the strongest academic objection;
- directly contrary primary or technical evidence;
- a materially different interpretation of the same evidence; or
- a failure condition that would weaken the favored view.

Record the result even when no material contrary evidence is found.

## Source policy

Evaluate the recovered item and its suitability to the claim, not the host domain alone.

Prefer, as appropriate:

- primary texts and critical editions;
- manuscript repositories, collations, and corpora;
- academic lexica and grammars;
- peer-reviewed scholarship;
- academic monographs and edited volumes;
- specialized technical commentaries;
- dissertations/theses, working papers, and identifiable preprints when they materially extend discovery or represent relevant scholarship.

Use `academic-source-architecture.md` for the functional routing map and concrete source ecosystems. Its examples are starting points, not an exhaustive whitelist.

Secondary/discovery sources may point toward stronger evidence but cannot silently erase directly relevant contrary evidence.

## Provenance gate

Before using a source for a material claim:

- confirm the source treats the focal object/reference;
- confirm exact forms/data when material;
- confirm a cited witness preserves the focal passage;
- confirm bibliographic identity before printing author/title/date/DOI/edition;
- preserve URL/DOI or stable locator for sources actually used when available;
- if identity or location is uncertain, mark it unconfirmed or omit the uncertain field;
- never transplant true evidence from another verse, manuscript, work, or unit.

## Fidelity from search to synthesis

Every material evidence item must reach one of these states before phase closure:

- incorporated in a decision/claim;
- explicitly contradicted by stronger evidence;
- downgraded with reason;
- left indeterminate;
- demonstrated irrelevant to the dependent claim.

Every active material academic-coverage record must also be eligible for closure before `SEARCH_COMPLETE`:

- `discriminating_sufficiency.status` = `met` or `limited`;
- `academic_coverage_sufficiency.status` = `met` or `limited`;
- `saturation_status` = `eligible` or `limited`;
- no unresolved material coverage gap remains unless the coverage status is explicitly `limited` and the limitation is documented.

Silence is not a state.
