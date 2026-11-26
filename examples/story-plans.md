# Routing checks: start with the evidence, end with the chart

These are compact planning fixtures, not output scripts. Synthetic inputs are explicitly marked and must never appear as reported findings.

## Same source, two editorial questions (technical article)
- Actual source: [Uber Engineering, *Optimizing Uber's Agent Skills*](https://www.uber.com/us/en/blog/optimizing-ubers-agent-skills/). Trace evidence through [the example ledger](uber-evidence.tsv).
- “How was evaluation designed?” → Method-first. Proposed split 5/80/15 is design guidance: make a table or labeled composition with a clear “recommended” label; no Sankey flows or claim that production usage followed the split.
- “How did a warehouse-query Skill change execution?” → Benchmark-first. Group comparable no-Skill/with-Skill ratios only after normalizing to with-Skill=1; use separate rows for calls, errors and time. Do not plot an 87% win rate on the ratio axis. Hold comparison context and targeted task in the same frame.

## One statistic, three possible claims (synthetic)
- An observed 4pp difference between volunteers and nonvolunteers, in a survey with no assignment → Observational association. Use paired dots/uncertainty if available. Age may be a confounder; avoid a causal arrow.
- A 4pp estimated target-outcome difference after randomized assignment, with 95% CI 1–7pp → Experimental. Lead with assigned intervention/comparator and a 4pp point with interval and null at zero, then population and horizon. Use a small allocation flow only if counts are reported.
- A proposal to adopt new eligibility rules citing the randomized result → Argument. Hero map: outcome evidence → warrant (target effect is decision-relevant in this setting) → conditional recommendation; operational feasibility separately limits the proposal. Evidence from the trial can be a supporting chart, not the whole argument.

## When a Sankey fails (synthetic)
- Same monthly population, links show A→X=65, A→Y=35; verify A=100 and X+Y=100; units are cases. A two-stage Sankey can render. If 10 cases move from X to a separately identified exit later in the same cohort, name exit and follow the intermediate balance before drawing a multi-stage version.
- If the source only gives a total of 100 entries in January and 65 completions in February without matching records, draw separate milestones or labeled counts. The 35-case balance would be an invented cohort split.
