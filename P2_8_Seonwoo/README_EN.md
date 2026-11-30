# P2.8 Rest alpha control — Seonwoo Kim

- Start with `04_docs/REPORT_EN.md`, then `03_results/figures`, followed by `03_results/tables`.
- `01_data`: exact PSD inputs for 149 participants and 64 channels, reference analysis CSVs, and original source hashes/locations.
- `02_code`: PSD extraction, spectral fitting, statistics, sensitivity analyses, validation, and figure/document generation.
- `03_results`: EEG spectral features, before/after tests, sample membership, intermediates, validation, and figures.
- `04_docs`: full Korean and English reports, methods, data dictionary, team integration guide, and GitHub source snapshots.
- Each Figure folder contains one PNG, one standalone HTML that opens in Edge, and one Word file with equivalent Korean and English explanations. Images contain only charts, titles, axes, and legends.
- The approximately 3.09 GB of original EEG are not duplicated. Exact analysis PSDs are included to reproduce fitting, statistics, and figures. Raw EEG re-extraction requires the source manifest and Google Drive access.
- Main results: primary N2 ΔC group difference q=.0068, C window-by-group interaction q=.0031, and Rest E group difference q=.0081. Some sensitivity specifications yield q≥.05; results do not hold universally across all choices.

## Reproduce from the included PSDs

Run from the extracted `P2_8_Seonwoo` folder using Python 3.11 or later (tested environment in `02_code/environment_versions.json`).

```bash
python -m pip install -r 02_code/requirements.txt
python 02_code/fit_rest_spectra.py
python 02_code/run_p2_8.py
python 02_code/blink_joint_sensitivity.py
python 02_code/validate_results.py
python 02_code/publication_figures.py
python 02_code/build_documents.py
```

For raw EEG re-extraction, download all .set/.fdt pairs in the source manifest into one folder, retain their filenames, then run:

```bash
python 02_code/extract_rest_spectra.py --raw-dir /path/to/Rest
```

`extract_rest_spectra.py` is optional when using the included PSDs. `upstream_reference` contains unmodified historical comparison scripts; run the new scripts listed above for P2.8. The frozen FOOOF version may print a deprecation notice; the notice is expected and does not indicate a failed fit. Figure text falls back to an installed sans-serif font; Arial and Noto Sans CJK KR are recommended for Word rendering. The analysis does not require a browser or network after installation.

See `04_docs/TEAM_HANDOFF_EN.md` for exact target paths. No shared repository files were changed.
