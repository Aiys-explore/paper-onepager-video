# Local renderer and manifest
`python scripts/render.py examples/uber.json --out /tmp/uber-paper --still`
or omit `--still` to render the MP4 with an original, sampled grand piano loop.

Dependencies: Python 3.10+, Pillow; for MP4 FFmpeg/ffprobe, NumPy, libfluidsynth and a General MIDI SF2 that includes instrument 0. Defaults to the system TimGM6mb.sf2 if present. With no SF2, use `--audio path.wav` to supply a user-authorized, already looped 15-second track. No online services or account credentials required. Do not install on the user's computer without permission.

The JSON is the editable source. All labels and text should be concise. The renderer measures lines and fails rather than clip text that overflows. The output raster is 1440×2036 (A4 ratio), H.264/AAC at 24fps. To keep exact A4 print geometry, use the PNG on an A4 page without stretching.

Root keys: `title`, `subtitle`, `abstract`, `keywords`, `reference`, `credit`, `columns` (exactly two lists), optional `language` (zh default, en for English labels), `kicker`, `edition`, `logo` (path relative to JSON or absolute). Each section has `id`, `title`, `blocks`. Block types:
- `text`: `text` string, usually two to four lines.
- `table`: `caption` and `rows` of label/value pairs; values wrap in their own column.
- `mini_bars`: compact single-series zero-based vertical bars. Supply `caption` with source scope and units, positive `max` and 2–5 `rows` of `[label,value]` using the same unit and denominator. The labels remain visible through the cycle.
- `bars`: `caption`, `max`, `series` (two legend labels), `rows` of label/two nonnegative values. Use one comparable unit or normalize and state the baseline.
- `flow`: `caption`, `steps` (2–5 short labels). Fixed positions with a moving edge trace.
- `relation_graph`: `caption`, `left` and `right` arrays of `[id,label]`, and `links` of `[leftId,rightId]`. Use this for directed cross-column relations such as claim-to-evidence or actor-to-role. The caption should say what an arrow means. It does not infer causality.
- `sankey`: same two node arrays, with `links` of `[leftId,rightId,value]` and a common `unit`. Link widths and node totals come from one positive finite value per edge. Supply every in-scope destination, including verified losses or residuals where applicable; the renderer cannot verify reconciliation to the primary source. Each side has 1–4 nodes and the chart accepts up to 12 distinct links (the same limits apply to `relation_graph`). A link too thin for the panel fails instead of being widened. Use a separate truthful figure for multi-stage flows or arbitrary graph topology. Strokes animate over already-visible data; only the emphasis moves. See [diagram-render.json](../examples/diagram-render.json) for a synthetic fixture.
Add or remove blocks to rebalance the columns. Keep the exact numbers in the evidence ledger if labels use rounded values.

Specify `--body-font`, `--heading-font`, `--latin-font` and `--number-font` to match local assets, and `--soundfont` to override the preset. The `--audio` route checks duration and sampled seam before encoding; it does not acquire music. Inspect before delivery; an exact container duration alone does not certify a pleasant loop.

For a compact paper-style layout, set `body_size:24`, `line_spacing:1.5`, `compact_spacing:true`. Section/figure gaps can compress independently; preserve body leading. When reusing a recorded classical clip, render the chosen licensed performance as a looped 15-second stereo 48 kHz WAV and pass `--audio`. Keep performer, source and license in the handoff. No music files are bundled.

Optional `text_highlights` is an array of `{"phrase":"exact phrase","at":[start_s,end_s]}`. Each phrase must appear exactly once in the abstract or body. The renderer refuses selections exceeding 20% of non-space body and abstract characters, uses a reversible color pulse, and keeps the still preview unchanged.
