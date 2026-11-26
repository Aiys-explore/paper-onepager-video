---
name: paper-onepager-video
description: Turn a PDF, research report, technical article, or meeting transcript into a dense fixed-camera A4 one-pager and optional short looping MP4 with animated charts and piano. Use when the user asks for a paper-style explainer, one-page research video, or revisions to one. Not for narrated slide decks or automatic social publishing.
---

# Paper one-pager video

## 1. Read and check the source
- Read the supplied document or webpage, including tables, figure notes, dates and limitations. For a transcript, retain timestamps. If the source is inaccessible, ask for the PDF or text; do not depict a guessed summary.
- Keep a small evidence ledger: display claim, original page/section/link, unit/time/base, and whether it is a reported result, an independently calculated result, or an interpretation. Recompute arithmetic. Keep forecasts distinct from outcomes; do not present a single experiment as a population-wide result.
- Route by the main claim and the evidence behind it. Use [story frameworks](references/frameworks.md) to select a spine and outline the A4 page; do not impose methods/results on proofs, arguments or mechanism walkthroughs. Summarize in original wording.

## 2. Make and inspect the still page
- Default: full-page A4 portrait, paper background, dark ink, one accent, thin rules, two columns, numbered headings, figure/table captions with units, reference line and separate author credit. Use [visual aids](references/visual-aids.md) to select a figure for the claim. Record viewer task, evidence IDs, encoding and why; choose one main figure plus an optional small supporting figure or table. Prefer legible density and concrete evidence over large decorative cards.
- Choose the language to match the source or target audience. For articles and bilingual material, follow the current request and context. Chinese copy has no artificial spaces between Chinese, English and numbers. Prefer Song body, Kai headings, Georgia numerals, Times New Roman Latin; check fallback glyphs. Use an authorized logo only if supplied.
- For research-report one-pagers, lead with the report’s thesis, then a paper-style abstract and prose on why, evidence, model, and verification. Use the compact A4 starting point: body size 24, 1.5× text line spacing, four small charts when the evidence warrants it, and still approval before animating. Keep chart selection tied to a specific reading task. For classical music, prefer a rights-cleared performance recording cut to 15 seconds; retain the title, performer, source and license. Keep the selected recording consistent across revisions unless requested otherwise.
- Use the data contract in [references/rendering.md](references/rendering.md) and render a PNG. Inspect it at full size and phone scale; check columns, wraps, labels and cropped glyphs. Run Declauding if available and requested, then review the actual copy manually. If the user requests a still approval gate, stop at the preview until approval. An explicit request for the complete video permits rendering without an intermediate approval.

## 3. Animate meaning without moving the page
- Default when matching the approved short format: exact 15 seconds. Keep camera, title, body text and axes fixed. Animate charts, underline strokes and flow traces concurrently in the first ~2 seconds; stagger just enough to make dependencies clear and allow the finished state to hold. Keep the takeaway and essential figure values readable through the reset. Return subtle overlays to their opening state near the seam. A longer duration or different pacing is only for a changed brief.
- Optional text cue: animate a small selection of thesis and evidence phrases from lighter to deeper color and back. Cover at most one fifth of abstract and body text combined. Keep the rest of the text fixed and readable; schedule short staggered pulses whose final state matches the first frame.
- Use original or authorized music. If no classical recording or other track is specified, the bundled fallback is sampled piano at 128 BPM: 8 bars in 4/4 = exactly 15 seconds. No narration unless requested. Build a continuous loop, not a fade-to-silence at every repetition.
- Keep a separately traceable story plan; see [worked examples](examples/story-plans.md). Render the chart from the same manifest as the page. Verify decoded first/mid/last frames, exact video and audio duration, visible motion, frame bounds, and an audible track without an obvious loop click.

## 4. Deliver
Attach MP4; add a separate high-resolution still when useful. If requested, provide separately copyable X text with direct phrasing, source attribution, and no invented personal experience. External publication requires explicit approval of the exact content, media and destination, then verify the actual post.
