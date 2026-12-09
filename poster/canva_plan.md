# Canva build plan (Dec 8)

How to build the poster decided in `content_plan.md` in Canva. This file covers only **where things go and how they are made in Canva**. All text and numbers come from `content_plan.md` → Section contents, and every number is checked against `results_summary.md`.

Canva design: https://www.canva.com/design/DAHdD2xQjqU/edit (one page; skeleton saved Dec 8, see Status).

## Status (Dec 8)

**Done (saved in Canva):** build-order steps 1 and 2.
- Title band with the working title (fits in 2 lines at 96 px), the one-sentence message (36 px) and a names / BME54701 / Team # line to fill in.
- All six section headers (72 px, bold) with a 6 px rule under each; the bottom band with 4 column headers (48 px) and grey dividers.
- Grey placeholder boxes at each figure's final size, labelled with the figure name and its target size in cm. Callout boxes (`#FFF4E5`, orange bar) for "Why K = 5" (3c) and the primary test (6).
- Text boxes at their final width and size, in grey italics and tagged with the owner ("[Minseo]", "[Bohyeon]", …). Section 2 already has the real cohort line and the 149 → 139 → 136 → 135 flow.
- Four current figures uploaded and placed as scaled mock-ups, marked "MOCK-UP (scaled)": `fig_subset_stability`, `fig_E_across_tasks`, `fig_conflict_N2_by_group`, `fig_model_comparison`. Replace each with Canva's "Replace" when the redrawn version exists; it keeps its position.

**Where the built skeleton differs from the plan below:**
- Title band is 0 → 410 px (not 340), so the title, the message and the names line all fit. Title at 96 px (72 pt, the minimum for titles) instead of 120 px; message at 36 px instead of 53 px. Sections 1–2 start at y 440 (not 370) and keep their bottom at 824, so they have room for about 6 lines of body text.
- Section 3 has no separate message line under its header: the figures start at y 959, and the message goes into the "Why K = 5" callout next to 3c. With its own line, section 3 ran over its 39 cm.
- Text is in Canva's default font: the Canva tools could not set Arimo. Switch it by hand (Select all → font).

**Adjustments, Dec 8 (second pass):** placeholders and mock-ups resized to the new figure sizes (section 3 table), so the redrawn PNGs go in with "Replace". Built in Canva: the pipeline schematic (6 boxes, no maps), the K = 4–7 metric table with its note, the 3b caption, the "Why K = 5" callout (4 bullets), and the robustness table. Section start and end positions, font sizes and the owners' text boxes are unchanged.

**Figures placed, Dec 8 (third pass):** the print PNGs are in at their exact size, with no scaling, cropping or stretching: 3a `fig_K_progression` (1436 × 680), 3c `fig_subset_stability` (2079 × 604), 4 `fig_E_across_tasks` (2948 × 529), 5 `fig_conflict_N2_by_group` (1436 × 529), 6 `fig_model_comparison` (1436 × 699). The old mock-ups, their "MOCK-UP (scaled)" labels and the grey placeholders under them are gone. 3b is now the stacked-embeddings slot (1436 × 605) with a mock-up: `template_K4_embedding.png` above `template_K5_embedding.png`, each 919 × 302, centred, labelled "MOCK-UP". The K = 4–7 metric table is deleted; its point is in the "Why K = 5" box. The 3b caption is at y 1569 (not 1574) with line height 1.0: at 32 px it wraps to 3 lines, and with the 1.2 line height or at y 1574 it ran into 3c.

**Still to do:**
- [x] Font → Arimo (done by hand; the PDF embeds Arimo Regular, Italic and Bold).
- [x] Section texts in their boxes (saved Dec 8, fourth pass): "[owner] …" instruction lines removed, placeholder grey italics switched to body style, section 6 callout written (AUCs 0.723 → 0.696, ΔAUC M3 − M2 −0.011 [−0.051, +0.028], takeaway). Section 1 ends at y 824. Conclusion and Limitations shortened by Chuong to fit (Minseo to check the wording); References at 24 px (team decision, Dec 8), so it ends at 4397. Other font sizes unchanged.
- [ ] Reviews: schematic (Seonwoo), robustness table (Bohyeon). The table rows now match `content_plan.md` / `results_summary.md` (blink: 9 Simon recordings excluded, +2.47 pp, q 0.010; alpha: +2.70 pp, q 0.0068). "Why K = 5" checked and its mark removed (Dec 8).
- [x] q 0.0068 (robustness table): in `results_summary.md`, Robustness of N2 ΔC (P2.8 row, q_bh 0.006819).
- [x] 3b: the original `template_K4_embedding.png` / `template_K5_embedding.png` stack stays as the final figure (decided Dec 8; the generated `fig_K_embedding_stacked.png` is not used). "MOCK-UP" label removed (saved Dec 8); the grey box behind it was deleted (Dec 8, fourth pass).
- [x] Step 6: PDF exported Dec 8 (Canva PDF "pro", 1 page, 2384 × 3370.5 pt, Arimo embedded).
- [x] Step 7: number check (Dec 8). Every number in the Canva text is in `results_summary.md`; the claims were checked in context (control ΔC −1.96, 4 of 10 subsets D-like, K = 5 D/E 100% from n = 90, AUCs, ΔAUC CI). Figure numbers are checked by `scripts/poster_figures.py`. Fixed on the way: robustness table rows filled in, placeholder brackets removed from the names line, "Why K = 5" heading moved back into its box after the 3c row was moved.
- [x] Step 8a: final file `poster/UG5_poster.pdf` (re-export from Canva if anything changes after the team read-through).
- [ ] Content validation: more rounds before submission (decided Dec 8). Re-export `UG5_poster.pdf` after each round of changes.
- [ ] Step 8b: email `UG5_poster.pdf` to the TA before Wed Dec 9, 23:59, on hold until validation is done (email text drafted, not sent).

## 1. The canvas

| Item | Value |
|---|---|
| Page | 3179 × 4494 px = **A0 portrait at 96 px/inch** (84.1 × 118.9 cm). Keep it; do not resize. |
| Conversion | **1 cm = 37.8 px**; 1 pt = 1.333 px |
| PDF check | Canva "PDF Print" of this page should be 2384 × 3370 pt. Check after export (poppler is not installed, so no `pdfinfo`): `.venv/bin/python -c "import pypdf; print(pypdf.PdfReader('team#_poster.pdf').pages[0].mediabox)"` → about `[0, 0, 2384, 3370]` |
| Margins | 3 cm left/right (113 px), 1.5 cm top/bottom (57 px), 0.8 cm (30 px) between sections, 2 cm (76 px) between the two columns |
| Columns | Full: x = 113, w = 2948 px (78 cm). Left half: x = 113, w = 1436 px (38 cm). Right half: x = 1625, w = 1436 px |

### The height budget has to shrink by 7 cm

The budget in `content_plan.md` (8 + 13 + 42 + 20 + 30 + 6 = 119 cm) fills the whole 118.9 cm with **no top/bottom margin and no gaps**. With 1.5 cm margins and five 0.8 cm gaps, there are 111.9 cm for content. Proposed budget:

| Section | content_plan | Canva | y top → bottom (cm) | y top → bottom (px) |
|---|---|---|---|---|
| Title band | 8 | **7.5** | 1.5 → 9.0 | 57 → 340 |
| 1 Background · 2 Data & pipeline | 13 | **12** | 9.8 → 21.8 | 370 → 824 |
| 3 Unsupervised: how many states? | 42 | **39** | 22.6 → 61.6 | 854 → 2329 |
| 4 Finding 1: E across tasks | 20 | **19** | 62.4 → 81.4 | 2359 → 3077 |
| 5 Finding 2 · 6 Prediction | 30 | **28.5** | 82.2 → 110.7 | 3107 → 4185 |
| 7 Conclusion · Limitations · Future · Refs | 6 | **5.9** | 111.5 → 117.4 | 4215 → 4438 |

## 2. Style (set once, then copy)

| Element | Font | Size (pt → Canva px) | Colour |
|---|---|---|---|
| Poster title | Arimo Bold (metric twin of Arial, which the figures use) | 90 pt → **120 px** | white on title band |
| One-line message, names, team # | Arimo | 40 pt → 53 px / 32 pt → 43 px | white / light grey |
| Section header ("3 Unsupervised: how many states?") | Arimo Bold | 54 pt → **72 px** | `#1F2937` text, 6 px rule underneath |
| Body text, bullets | Arimo | 28 pt → **37 px**, line height 1.25 | `#1F2937` |
| Captions, table text | Arimo | 24 pt → **32 px** (the minimum) | `#4B5563` |

- Background white; title band `#1F2937` (dark slate), full page width, 0 → 340 px.
- Section panels: no boxes, or a very light `#F3F4F6` fill with 16 px corner rounding. Pick one and use it everywhere.
- **Colours with meaning stay reserved for data:** PD `#D55E00`, control `#0072B2`, states A `#E69F00`, B `#56B4E9`, C `#009E73`, D `#CC79A7`, E `#6A3D9A`. Do not use them as decoration. When text names a state or a group, it may be coloured to match (for example "**E**" in purple).
- Callout boxes (Section 6 primary test, Section 3 "why K = 5"): `#FFF4E5` fill, `#E69F00` 4 px left bar. This is the same fill the subject-flow figure uses.

## 3. Figures: what to upload and at what size

Upload **300-dpi PNGs** from `poster/figures/print/` (not SVG: `svg.fonttype: none` keeps text as live text, and Canva would substitute the font). Place each PNG **at its print size, not scaled**. Scaling down shrinks the 22–32 pt figure text below the 24 pt minimum. So almost every figure has to be regenerated at the height the budget allows:

Sizes updated Dec 8 (the placeholders and mock-ups in Canva are already at these sizes, so a redrawn PNG goes in with "Replace").

| Section | Figure | Exists? | Size now (cm) | Size needed (cm, w × h) | px in Canva (w × h) | Canva x, y |
|---|---|---|---|---|---|---|
| 2 | Pipeline schematic | built in Canva | — | 6 boxes + arrows | 1436 × 150 | 1625, 660 |
| 3a | `fig_K_progression` | placed | 38 × 18 | **38 × 18** | 1436 × 680 | 113, 959 |
| 3b | stacked embeddings (K = 4 above K = 5): original `template_K4/K5_embedding.png` | placed (final) | — | **38 × 16** | 1436 × 605 | 1625, 959 |
| 3c | `fig_subset_stability` | placed | 55 × 16 | **55 × 16** | 2079 × 604 | 113, 1673 |
| 4 | `fig_E_across_tasks` | placed | 78 × 14 | **78 × 14** | 2948 × 529 | 113, 2548 |
| 5 | `fig_conflict_N2_by_group` | placed | 38 × 14 | **38 × 14** | 1436 × 529 | 113, 3407 |
| 6 | `fig_model_comparison_v2` (placed Dec 9, replacing `fig_model_comparison`; takeaway line and conclusion bullet 3 updated) | placed | 38 × 18.5 | **38 × 18.5** | 1436 × 699 | 1625, 3450 |

`fig_K_embedding.png` and `fig_K_embedding_stacked.png` are not used: 3b keeps the original `template_K4_embedding.png` above `template_K5_embedding.png`.

No scalp-map row in the schematic: the maps are shown in 3a.

The regenerations are a figsize change per function in `scripts/poster_figures.py`, plus the two new figures. The number check runs again on each. If a figure cannot be made that short and stay readable, use the cut order in `content_plan.md` (first the K = 5 panel of `fig_subset_stability`).

## 4. Section by section (positions in px)

Every section starts with its header (72 px text + rule ≈ 2.5 cm = 95 px). The text for each block comes from the matching part of `content_plan.md`.

**Title band (y 57 → 340, full width).** Title at 120 px, two lines at most. The one-line message underneath at 53 px. Names, affiliation, course BME54701 and team # on the right or on a third line at 43 px. A university logo, if wanted, at the right edge, ≤ 250 px tall.

**1 Background & question (x 113, y 370, w 1436, h 454).** Header, then 3 bullets (37 px). Research question last, in italics. That is about 7 lines at 37 px, so it fits.

**2 Data & pipeline (x 1625, y 370, w 1436, h 454).**
- Cohort line: "100 PD / 49 controls · 64-ch EEG · Rest, Simon, Oddball, Timing · MoCA".
- Flow line in bold: **149 → 139 → 136 → 135 (57 MoCA < 26)**; Oddball 142, Timing 136.
- Schematic (built Dec 8; Seonwoo reviews), in the space under the cohort and flow lines (y 660 → 810): one row of 6 rounded boxes (209 × 150 px, 36 px apart, grey fill) joined by arrows, 32 px text, **no scalp maps**: *Rest + Simon EEG* → *GFP peaks* → *k-means, K = 5 (see §3)* → *back-fit to 4 tasks* → *coverage, conflict ΔC* → *stats / ML*.

**3 Unsupervised: how many states? (y 854 → 2329, full width).** No separate message line: the figures start right under the header.

| Element | x | y | w × h (px) |
|---|---|---|---|
| 3a `fig_K_progression` | 113 | 959 | 1436 × 680 |
| 3b stacked embeddings (final, original images: K4 at 1884, 959 and K5 at 1884, 1262, each 919 × 302) | 1625 | 959 | 1436 × 605 |
| 3b caption (32 px, 3 lines, line height 1.0) | 1625 | 1569 | 1436 × 102 (ends 1671) |
| 3c `fig_subset_stability` | 113 | 1673 | 2079 × 604 |
| 3c "Why K = 5" callout | 2230 | 1673 | 830 × 605 |

- **Metric table: removed** (Dec 8, third pass). Its point ("silhouette ranks K = 4 first, 0.642 vs 0.500") is the first bullet of the "Why K = 5" box.
- **3b caption** (placed): "Per-subject maps the clustering was fit on (in-sample; illustration only; UMAP/t-SNE distances are not meaningful). At K = 4, C absorbs D; at K = 5, C and D separate. E has the lowest silhouette (0.213)."
- **"Why K = 5" callout** (placed, 32 px bullets, heading marked [Chuong to confirm]):
  - Silhouette ranks K = 4 first (0.642 vs 0.500), but K = 4 is not stable: its 4th map is D-like in 4 of 10 15-subject subsets and in Rest-only / Simon-only fits.
  - K = 4 always loses a state: D merges into C, or E is missing.
  - K = 5 recovers D and E in every subset from n = 90 (|r| ≥ 0.9).
  - E matches the published K = 5 E (Zanesco 2020, |r| = 0.868).

**4 Finding 1: state E across tasks (y 2359 → 3077, full width).** Header, then 2 lines of text with the key numbers (task E increase; PD lower E and more B; "holds descriptively with K = 4"). Then `fig_E_across_tasks` 2948 × 529 at y 2548.

**5 Finding 2: conflict C, N2 (x 113, y 3107 → 4185, w 1436).** Header; bullets at most **4 lines** (Bohyeon), y 3212 → ~3397; `fig_conflict_N2_by_group` 1436 × 529 at y 3407; robustness table (built Dec 8, marked [Bohyeon to confirm]) at y 3950 → 4118: 2 columns × 3 rows, one line per row, 32 px:

| Check | N2 ΔC result |
|---|---|
| Without state E (A–D maps) | holds (+2.43 pp, p_FWER 0.0024) |
| Blink-cleaned / blink-excluded | holds |
| Alpha + aperiodic adjusted | holds (q 0.0068) |

The p_FWER = 0.004 of the main test stays in the bullets and is the only p-value there. q 0.0068 is in `results_summary.md` (Robustness of N2 ΔC, P2.8 row).

**6 Prediction (x 1625, y 3107 → 4185, w 1436).** Header, then the callout box (primary test M0 → M3, AUCs, **ΔAUC M3 − M2 = −0.011 [−0.051, +0.028]**, takeaway line), y 3207 → 3437. Then `fig_model_comparison_v2` 1436 × 699 (18.5 cm) at y 3450 → 4149 (Dec 9: replaces `fig_model_comparison`, same size and position; update the takeaway line per `content_plan.md` §6). At 19 cm the takeaway line ran about 10 px past the bottom of the section.

**7 Bottom band (y 4215 → 4438, full width).** Four columns separated by thin grey rules: Conclusion (w ~1000, 3 short bullets), Limitations (~700), Future work (~550), References (~600). At 37 px only about 4 lines fit in 5.9 cm, so this band uses **32 px** text. References need ~24 px (18 pt), which is under the 24 pt rule. The team decides: smaller references, or a QR code to a references/handout page.

## 5. Build order in Canva

1. **Skeleton (done Dec 8):** title band, the 6 section headers + 4 bottom-band headers at the positions above, grey placeholder rectangles at each figure's final size, and placeholder text boxes at the right width and font size. Placeholders show at once whether the text the owners send fits.
2. **Existing figures (done Dec 8):** upload and place `fig_subset_stability`, `fig_E_across_tasks`, `fig_conflict_N2_by_group` and `fig_model_comparison` as they are, as mock-ups (scaled into their boxes). Replace them with the regenerated print sizes when those are made.
3. **Text, Tue Dec 8, 18:00:** paste each owner's reviewed text into its box. If it overflows, the owner shortens it. Do not reduce the font.
4. **New figures (done Dec 8):** `fig_K_progression`, `fig_subset_stability`, `fig_E_across_tasks`, `fig_conflict_N2_by_group` and `fig_model_comparison` placed at print size. 3b keeps the original stacked K4/K5 embedding images; `fig_K_embedding_stacked.png` is not used.
5. **Native elements (done Dec 8, to be reviewed):** pipeline schematic (Seonwoo), robustness table (Bohyeon), "Why K = 5" callout (Chuong). The metric table was removed.
6. **Draft PDF, Wed Dec 9, 12:00:** Share → Download → **PDF Print**, flatten off, crop marks off. Check the page size with the pypdf line in section 1 (about `[0, 0, 2384, 3370]`) and look at every figure at 100 % zoom.
7. **Number check:** go through the PDF against `results_summary.md` (checklist item 13). Canva text is not covered by the script's automatic check, so every hand-typed number has to be checked by eye.
8. **Final:** rename to `team#_poster.pdf`, email to the TA before Wed Dec 9, 23:59.

## 6. Open decisions

- [x] Accept the 7 cm budget cut above (built that way).
- [x] Regenerate the four existing figures at the new heights (section 3; done Dec 8).
- [x] Bottom band: references at 24 px (18 pt), decided Dec 8.
- [x] Logo: yes (title band, right); team number UG5.
- [ ] Who edits in Canva. Canva has no merge, so only one person should move layout elements at a time. Text owners paste into their own boxes only.
