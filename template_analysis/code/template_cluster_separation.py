"""Spatial separation of group-level microstate clusters (K4-K7): PCA / UMAP / t-SNE + silhouette,
plus K4/K5 between-state distance tables.

Input : results/templates/templates_K{4..7}.fif (pycrostates ModKMeans; path from config.yaml)
Run   : .venv/bin/python template_analysis/code/template_cluster_separation.py   (from the repo root)
        fitted_data      (64, N)  maps used to fit the group clustering (subject-level maps, ~138-139 subjects x K)
        labels_          (N,)     cluster label of each map
        cluster_centers_ (K, 64)  group templates, cluster_names = state names
NOTE  : In K5 and K6 the stored labels_ do not follow the order of cluster_centers_ (the centers were reordered
        after fitting). Each label group is matched one-to-one to the template that equals its polarity-invariant
        centroid (|r| must be > 0.99, Hungarian matching); the mapping is logged in results/template_qc.csv.
NOTE  : These maps are the clustering's own training data -> all values are IN-SAMPLE cluster separation.
Distance: d(x_i, x_j) = 1 - |corr(x_i, x_j)| on the 64-channel maps (never on 2-D embeddings).
"""
import argparse
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import linear_sum_assignment
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.metrics import silhouette_samples
import umap
from pycrostates.io import read_cluster
warnings.filterwarnings("ignore", module="umap")

import sys
REPO = Path(__file__).resolve().parents[2]            # repo root (template_analysis/code/ -> repo)
sys.path.insert(0, str(REPO))
from src import io as pio                             # repo-relative paths from config.yaml
_CFG = pio.load_config()
ROOT = REPO / "template_analysis"                     # outputs: template_analysis/{figures,results}/
TEMPLATE_DIR = pio.results_dir(_CFG, "templates")      # results/templates/templates_K{k}.fif
KS, SEED = (4, 5, 6, 7), 42
FOCUS_K, FOCUS_STATE, FOCUS_COLOR = 5, "E", "#D62728"
PALETTE = ["#4C72B0", "#55A868", "#8172B2", "#CCB974", "#64B5CD", "#937860", "#8C8C8C"]
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300})

def norm_maps(X):
    """Remove the channel mean of each map and scale it to unit norm (dot product = Pearson r)."""
    X = X - X.mean(axis=1, keepdims=True)
    return X / np.linalg.norm(X, axis=1, keepdims=True)

def match_labels(X, lab, T):
    """Map each stored label to the template equal to its polarity-invariant centroid (first right singular vector)."""
    k = T.shape[0]
    R = np.array([np.abs(T @ np.linalg.svd(X[lab == i], full_matrices=False)[2][0]) for i in range(k)])
    rows, cols = linear_sum_assignment(-R)
    if R[rows, cols].min() < 0.99:
        raise ValueError(f"Labels cannot be matched to templates unambiguously (min |r| = {R[rows, cols].min():.3f})")
    return dict(zip(rows, cols)), R[rows, cols].min()

def load_k(k):
    mk = read_cluster(TEMPLATE_DIR / f"templates_K{k}.fif")
    X, lab, T = np.asarray(mk.fitted_data, float).T, np.asarray(mk.labels_, int), np.asarray(mk.cluster_centers_, float)
    names = list(mk.cluster_names)
    assert X.shape == (lab.size, len(mk.info["ch_names"])) and T.shape == (k, X.shape[1]) == (len(names), 64)
    valid = np.isfinite(X).all(1) & (X.std(1) > 1e-12) & (lab >= 0) & (lab < k)
    X, lab, T = norm_maps(X[valid]), lab[valid], norm_maps(T)
    mapping, min_r = match_labels(X, lab, T)
    lab = np.vectorize(mapping.get)(lab)
    X = np.where(np.einsum("ij,ij->i", X, T[lab])[:, None] < 0, -X, X)   # x' = sign(corr(x, T_k)) * x
    qc = dict(K=k, N_total=int(valid.size), N_excluded=int((~valid).sum()), N_maps=int(valid.sum()),
              Stored_label_to_state=" ".join(f"{a}->{names[b]}" for a, b in sorted(mapping.items())),
              Label_reordered=any(a != b for a, b in mapping.items()), Centroid_template_min_abs_r=round(float(min_r), 4),
              Label_is_best_template=round(float((np.abs(X @ T.T).argmax(1) == lab).mean()), 4), Template_GEV=round(float(mk.GEV_), 4))
    return X, lab, T, names, qc

def colors_for(k, names):
    return {n: FOCUS_COLOR if (k == FOCUS_K and n == FOCUS_STATE) else PALETTE[i] for i, n in enumerate(names)}

def plot_embedding(k, X, lab, D, names, cols):
    pca = PCA(n_components=2, random_state=SEED).fit(X)
    emb = {"PCA": pca.transform(X),
           "UMAP": umap.UMAP(n_neighbors=15, min_dist=0.1, metric="precomputed", random_state=SEED).fit_transform(D),
           "t-SNE": TSNE(n_components=2, metric="precomputed", init="random", perplexity=30, random_state=SEED).fit_transform(D)}
    ev = pca.explained_variance_ratio_ * 100
    axl = {"PCA": (f"PC1 ({ev[0]:.1f}% var.)", f"PC2 ({ev[1]:.1f}% var.)"), "UMAP": ("UMAP 1", "UMAP 2"), "t-SNE": ("t-SNE 1", "t-SNE 2")}
    order = sorted(range(len(names)), key=lambda i: cols[names[i]] == FOCUS_COLOR)   # focus state on top
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.3))
    for ax, (m, Y) in zip(axes, emb.items()):
        for i in order:
            sel, foc = lab == i, cols[names[i]] == FOCUS_COLOR
            ax.scatter(*Y[sel].T, s=18 if foc else 10, c=cols[names[i]], alpha=0.95 if foc else 0.55, edgecolors="k" if foc else "none", linewidths=0.4)
        ax.set(title=m, xlabel=axl[m][0], ylabel=axl[m][1], xticks=[], yticks=[])
    handles = [plt.Line2D([], [], ls="", marker="o", ms=7, mfc=cols[n], mec="k" if cols[n] == FOCUS_COLOR else "none", label=f"{n} (n={(lab == i).sum()})") for i, n in enumerate(names)]
    fig.legend(handles=handles, loc="center right", frameon=False, title="Microstate")
    fig.suptitle(f"Microstate scalp maps, K = {k} (N = {len(lab)} maps)", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 0.87, 0.95))
    plt.savefig(FIG_DIR / f"template_K{k}_embedding.png", bbox_inches="tight"); plt.close()

def plot_silhouette(k, st, overall, cols):
    c = [cols[s] for s in st.State]
    fig, ax = plt.subplots(figsize=(0.9 * len(st) + 2.4, 3.6))
    bars = ax.bar(st.State, st.Mean_silhouette, color=c, edgecolor=["k" if x == FOCUS_COLOR else "none" for x in c], linewidth=1.3)
    ax.axhline(overall, ls="--", c="k", lw=1, label=f"Overall = {overall:.3f}"); ax.axhline(0, c="grey", lw=0.6)
    for b, v, n in zip(bars, st.Mean_silhouette, st.N_maps):
        ax.text(b.get_x() + b.get_width() / 2, v + (0.008 if v >= 0 else -0.008), f"{v:.3f}\nn={n}", ha="center", va="bottom" if v >= 0 else "top", fontsize=8, bbox=dict(fc="white", ec="none", pad=0.5, alpha=0.8))
    ax.set(xlabel="Microstate", ylabel="Mean silhouette score", ylim=(min(0, st.Mean_silhouette.min()) - 0.04, max(overall, st.Mean_silhouette.max()) + 0.1),
           title=f"K = {k}: state-wise silhouette (1 − |r|)")
    ax.legend(frameon=False, loc="upper right", fontsize=8)
    fig.tight_layout(); plt.savefig(FIG_DIR / f"template_K{k}_silhouette.png", bbox_inches="tight"); plt.close()

def state_distances(k, D, lab, T, names):
    """Long table of state pairs: template 1-|r| and mean map-to-map 1-|r| (diagonal = within-state, self-pairs excluded)."""
    Rt, rows = np.abs(T @ T.T), []
    for p, a in enumerate(names):
        for q, b in enumerate(names):
            blk = D[np.ix_(lab == p, lab == q)]
            md = blk[~np.eye(len(blk), dtype=bool)].mean() if p == q else blk.mean()
            rows.append(dict(K=k, State_1=a, State_2=b, N_1=int((lab == p).sum()), N_2=int((lab == q).sum()),
                             Template_abs_r=Rt[p, q], Template_distance=max(0.0, 1 - Rt[p, q]), Mean_map_distance=md))
    return pd.DataFrame(rows)

def nearest_states(df):
    out = []
    for (k, s), g in df.groupby(["K", "State_1"], sort=False):
        w, o = g.loc[g.State_2 == s, "Mean_map_distance"].item(), g[g.State_2 != s]
        t, m = o.loc[o.Template_distance.idxmin()], o.loc[o.Mean_map_distance.idxmin()]
        out.append(dict(K=k, State=s, N_maps=int(g.N_1.iloc[0]), Within_mean_map_distance=w, Nearest_state_template=t.State_2,
                        Nearest_template_distance=t.Template_distance, Nearest_state_maps=m.State_2, Nearest_mean_map_distance=m.Mean_map_distance,
                        Nearest_between_within_ratio=m.Mean_map_distance / w))
    return pd.DataFrame(out)

def plot_state_distances(df):
    vmax = df.Mean_map_distance.max()
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.3), gridspec_kw={"width_ratios": [4, 5]})
    for ax, k in zip(axes, (4, 5)):
        g = df[df.K == k]; n = list(dict.fromkeys(g.State_1))
        M = g.pivot(index="State_1", columns="State_2", values="Mean_map_distance").loc[n, n].to_numpy()
        im = ax.imshow(M, cmap="viridis", vmin=0, vmax=vmax)
        for i in range(len(n)):
            for j in range(len(n)):
                ax.text(j, i, f"{M[i, j]:.2f}", ha="center", va="center", fontsize=8, color="w" if M[i, j] < 0.6 * vmax else "k")
        ax.set(xticks=range(len(n)), yticks=range(len(n)), xticklabels=n, yticklabels=n, title=f"K = {k}"); ax.spines[:].set_visible(False)
    fig.colorbar(im, ax=axes, shrink=0.85, label="Mean 1 − |r| between maps")
    fig.suptitle("Between-state map distance (diagonal: within-state)", fontweight="bold")
    plt.savefig(FIG_DIR / "template_K4_K5_state_distance.png", bbox_inches="tight"); plt.close()

def main():
    overall, states, qcs, dist, tmpl = [], [], [], [], {}
    for k in KS:
        X, lab, T, names, qc = load_k(k)
        D = np.clip(1 - np.abs(X @ X.T), 0, None); np.fill_diagonal(D, 0)
        s = silhouette_samples(D, lab, metric="precomputed")
        st = pd.DataFrame([dict(K=k, State=n, N_maps=int((lab == i).sum()), Mean_silhouette=s[lab == i].mean()) for i, n in enumerate(names)])
        overall.append(dict(K=k, N_maps=len(lab), Overall_silhouette=s.mean())); states.append(st); qcs.append(qc)
        cols = colors_for(k, names)
        plot_embedding(k, X, lab, D, names, cols); plot_silhouette(k, st, s.mean(), cols)
        if k in (4, 5):
            dist.append(state_distances(k, D, lab, T, names)); tmpl[k] = (T, names)
        print(f"K={k}: N={len(lab)} (excluded {qc['N_excluded']}), labels {qc['Stored_label_to_state']}, overall silhouette={s.mean():.4f}")
    pd.DataFrame(overall).round(4).to_csv(RES_DIR / "template_overall_silhouette.csv", index=False)
    pd.concat(states).round(4).to_csv(RES_DIR / "template_state_silhouette.csv", index=False)
    pd.DataFrame(qcs).to_csv(RES_DIR / "template_qc.csv", index=False)
    dist = pd.concat(dist, ignore_index=True)
    dist.round(4).to_csv(RES_DIR / "template_K4_K5_state_distance.csv", index=False)
    nearest_states(dist).round(4).to_csv(RES_DIR / "template_K4_K5_nearest_state.csv", index=False)
    (T4, n4), (T5, n5) = tmpl[4], tmpl[5]
    cc = pd.DataFrame(np.abs(T4 @ T5.T), index=pd.Index(n4, name="K4_state"), columns=n5).reset_index().melt(id_vars="K4_state", var_name="K5_state", value_name="Template_abs_r")
    cc["Template_distance"] = 1 - cc.Template_abs_r
    cc.round(4).to_csv(RES_DIR / "template_K4_vs_K5_template_distance.csv", index=False)
    plot_state_distances(dist)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--template-dir", type=Path, default=TEMPLATE_DIR)
    ap.add_argument("--root", type=Path, default=ROOT)
    a = ap.parse_args()
    TEMPLATE_DIR, FIG_DIR, RES_DIR = a.template_dir, a.root / "figures", a.root / "results"
    FIG_DIR.mkdir(parents=True, exist_ok=True); RES_DIR.mkdir(parents=True, exist_ok=True)
    np.random.seed(SEED)
    main()
