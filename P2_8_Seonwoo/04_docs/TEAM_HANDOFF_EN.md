# P2.8 team handoff

- Prepared by Seonwoo Kim on 18 November 2026 from repository commit `c38656534e922c6bf732809069d691c2c60efe9e`.
- Copy `03_results/tables/p2_8_rest_spectral.csv` to `results/features/p2_8_rest_spectral.csv`. This is an EEG-only table with 149 rows and explicit QC flags; filter `rest_analysis_qc_pass == True` for the primary analysis. Do not treat all 149 rows as QC-passing.
- Copy `03_results/figures/Figure_01_Rest_spectra/seonwoo_p2_8_spectral.png` to `results/figures/seonwoo_p2_8_spectral.png`.
- Retain the other three figures and their HTML/Word companions for review and presentation. PNGs are 600 dpi; HTML contains vector SVG and needs no external assets.
- Main statistical deliverable: `p2_8_alpha_control_tests.csv`. Read `run`, `family`, and `model` together; never mix q-values from different families. `primary` is the pre-specified posterior median analysis. `original_reference` is the original full sample, not a matched baseline.
- Primary conflict sample: 111 (39 Control, 72 PD). N2 ΔC: +2.705 pp, 95% CI [1.076, 4.334], q=.0068. C window interaction: −3.022 pp, q=.0031. N2 D and theta ΔE are not BH-significant in this primary sample, and were already nonsignificant in its matched baseline.
- Primary RQ1 mixed sample: 113. Rest E group coefficient: −3.932 pp, q=.0081; occurrence: −0.337 per second, q=.0054. The matched baseline q-values were .0770 and .0518 respectively. Report original, matched baseline, and adjusted estimates separately.
- Primary paired changes: N=114, C −3.738 pp (q=.0115), E +2.090 pp (q=.0016). Centering makes the mean invariant to spectral adjustment: this is not proof of independence from alpha. With P2.7 blink-cleaned microstate outcomes, E remains significant (+1.950 pp, q=.0059), while C does not (−2.991 pp, q=.0657).
- Important limitation: N2 ΔC does not meet BH q<.05 under every spectral/inclusion specification (global q=.0642; Rest ICA exclusion q=.0562). Do not call it universally robust. P2.4 permutation validation is still separate.
- This package does not rerun RQ3, P2.3 transitions, or the original time-cluster tests. Scope and equations are in METHODS_EN.md; complete outcomes, exclusions, and sensitivity results are retained.
- EEG features are separated from minimal age/sex/group metadata. No MoCA/UPDRS columns are included in the new spectral table. Original EEG source links/hashes and exact PSD inputs allow traceability.
- Nothing has been committed, pushed, or sent to other team members. Integrate the files through the team's review process; shared config.yaml is unchanged.
