# Cue card: walking the poster (UG5)

Keywords only. Say it in your own words and point at the figure as you go. Full answers are in `qa_bank.md`.

**30-second hook:** "Brain states in Parkinson's differ from controls at rest and in three tasks, but they track the disease, not cognition. No model we tried beats age, sex and diagnosis."

| § | Point at | Say (keywords) | Numbers to have ready |
|---|---|---|---|
| 1 Background | text | PD → cognitive decline · EEG cheap · microstates = a few scalp patterns, ~100 ms each · gap: rest + tasks, shared maps, prediction · **question: do task maps add beyond rest EEG + behaviour?** | — |
| 2 Data | schematic | OpenNeuro · 100 PD / 49 controls · 64-ch · rest + 3 tasks · fit on Rest + Simon → 5 shared maps → back-fit to all 4 → coverage, ΔC → stats / ML | 149 → 139 → 136 → 135 · 57 MoCA < 26 |
| 3 How many states | 3a maps, then 3c, then Why K = 5 | draft K = 4 → full K = 5 · K = 4 unstable, loses D or E · K = 5 stable from n = 90 · E matches the literature · embeddings are illustration only | silhouette 0.642 vs 0.500 · E vs Zanesco |r| 0.868 |
| 4 Finding 1 | fig 4 | E up in every task vs rest · PD less E in every task · PD more B (Timing only same direction) | Task − Rest +1.80 / +2.73 / +1.73 pp · PD −4.03 / −6.16 / −3.73 pp · B +3.83 / +3.10 pp |
| 5 Finding 2 | fig 5, then robustness table | conflict trials: controls drop C in the N2 window (200–350 ms, mentioned in page 9 of the Dataset guide), PD don't · timed state effect, not theta power · holds without E, blink exclusion, alpha adjustment | −1.96 vs +0.44 pp · diff +2.46 pp, p_FWER 0.004 |
| 6 Prediction | callout, then fig 6 | adding layers M0 → M3 doesn't help · EEG alone ≈ chance for MoCA · but EEG detects PD → pipeline works · deep models (EEGNet, LaBraM) same story | AUC 0.723 → 0.696 · ΔAUC −0.011 [−0.051, +0.028] · PD: EEGNet 0.734 |
| Close | conclusion box | disease, not cognition · limits: order, levodopa, MoCA screen, N = 135 · next: bigger cohorts, continuous MoCA, fine-tuning, external validation | — |

**Hand-offs:** end your section with a one-line bridge to the next person, e.g. "…so E tracks the task. Then we asked about conflict — [name]?"

**If a judge interrupts:** answer, then say "where was I — section N", and continue. Don't restart.

**Practice:** the 30 s, 2 min and 5 min versions. Do the swap drill: everyone presents one section that isn't theirs.
