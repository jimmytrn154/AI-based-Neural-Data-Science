# Template cluster separation (K = 4–7)

This is an **in-sample** analysis of the per-subject maps that the group clustering was fit on: the `fitted_data` stored in `results/templates/templates_K{4..7}.fif`, which is K maps × about 138–139 people from Rest + Simon. It shows how well separated the group states are in map space. It is not a test on new data, because these maps are the clustering's own training data.

Run it from the repo root (about 15 s; paths come from `config.yaml`):

```bash
.venv/bin/python template_analysis/code/template_cluster_separation.py
```

**Distance:** 1 − |r| between 64-channel maps. Polarity is ignored, and distances are never measured on the 2-D embeddings.

**Label check:** each stored label is matched to its template (|r| > 0.99), and the mapping is logged in `template_qc.csv`. This matters because in K5 and K6 the stored labels do not follow the template order.

| Output | What it is |
|---|---|
| `results/template_overall_silhouette.csv` | Mean silhouette per K (K4 0.409, K5 0.343, K6 0.293, K7 0.281) |
| `results/template_state_silhouette.csv` | Silhouette per state and K |
| `results/template_qc.csv` | Number of maps per K, mapping from stored labels to states, centroid–template match, GEV of the templates on their own maps |
| `results/template_K4_K5_state_distance.csv` | Mean map distance within and between states, K4 and K5 |
| `results/template_K4_K5_nearest_state.csv` | Nearest state for each state, and the ratio of between-state to within-state distance |
| `results/template_K4_vs_K5_template_distance.csv` | Template–template \|r\| and 1 − \|r\| between K4 and K5 (K4 Central vs K5 E \|r\| = 0.986) |
| `figures/template_K{4..7}_embedding.png` | PCA, UMAP and t-SNE of the maps, coloured by state |
| `figures/template_K{4..7}_silhouette.png` | Silhouette plots |
| `figures/template_K4_K5_state_distance.png` | Heatmaps of the state distances |

**Reproducibility (Dec 5):**
- The Windows paths were replaced with repo-relative paths.
- The argument `compatibility_layout=True` was removed from `umap.UMAP`, because umap 0.5.12 no longer accepts it. Nothing else in the method changed.
- On rerun, the three silhouette and distance CSVs are byte-identical to the original Nov 22 outputs.
- The UMAP panels may look slightly different from the Nov 22 figures. No number depends on them.
