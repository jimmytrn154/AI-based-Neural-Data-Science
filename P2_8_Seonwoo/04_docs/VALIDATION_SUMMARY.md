# Validation summary

- PASS: all 298 raw source file sizes and SHA-256 hashes were recorded; every source pair was loaded.
- PASS: all 149 participant PSDs matched independent SciPy Welch calculations at rtol=1e-12; 3 complete EEG arrays matched MNE loading with maximum absolute discrepancy 1.14e-13 µV.
- PASS: B8 nine original effects and p/q values reproduced; maximum coefficient discrepancy 8.91e-15 percentage points.
- PASS: 20 original Wilcoxon tests reproduced. Sixty original mixed-model coefficients reproduced within 2.06e-12; optimizer-dependent p-values differed by at most 1.16e-5.
- PASS: 100 primary, original-reference, and joint-blink mixed-model fits converged. Warnings and fallback optimizers remain visible in diagnostics.
- PASS: planned family sizes, BH correction, matched sample construction, EEG-only feature export, absent-alpha encoding, and synthetic spectral-parameter recovery were checked.
- PASS: a separate replay from the included PSD arrays produced exact matches for 10 statistical/spectral CSV files and all spectral-model NPZ arrays.
- PASS: four publication figures and all eight Word pages were visually reviewed. Each figure folder has exactly PNG, HTML, and DOCX files. Korean and English explanations use paired full sections and identical result tables.
- Scope: this is computational and presentation verification, not external validation of the biological model. P2.4 permutation testing is not replaced.
