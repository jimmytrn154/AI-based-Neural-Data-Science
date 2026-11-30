"""Export condition-specific K=5 metrics from validated Simon checkpoints.

Place beside run_reextract.py. Example: python run_condition_metrics.py --all
No raw EEG is read, and existing extraction files are never modified.
"""

import argparse
import csv
import hashlib
import json
import shutil
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import yaml


ROOT = Path(__file__).resolve().parent
VERSION = "simon_condition_metrics_v1_1"
STATES = ["A", "B", "C", "D", "E"]
CONDITIONS = ["Congruent", "Incongruent"]
WINDOWS = {"analysis": [-200, 800], "n2": [200, 350], "theta": [400, 750]}
FS = 250.0
METRICS = ["mean_duration_observed_ms", "occurrence_observed_per_s",
           "coverage", "gev", "mean_duration_complete_ms"]

METHODS = """# Simon 조건별 추가 conflict 데이터

- 기존 137명, K=5 상태 A–E, Congruent/Incongruent의 재추출 결과를 이용한 기술통계임.
- 정답·badEpoch 제외·RT 150–1500 ms의 기존 시행 선택 기준을 유지한 결과임.
- 원본 EEG 재처리, 템플릿 재학습, 집단 비교, 통계검정은 이번 코드의 작업 범위 밖임.
- 아래 세 시간창은 기존 config.yaml에서 가져온 구간임. 이번 출력이 새로운 주 분석 시간창의 확정을 뜻하지는 않음.

## 시간창

| 이름 | 요청 범위(ms) | 실제 표본 시점(ms) | 표본 수/시행 | 표본 수 ÷ 250 Hz |
|---|---|---|---|---|
| analysis | −200~800 | −200~800 | 251 | 1.004초 |
| n2 | 200~350 | 200~348 | 38 | 0.152초 |
| theta | 400~750 | 400~748 | 88 | 0.352초 |

- 양 끝 범위에 포함되는 표본을 선택하는 기존 방식임. 빈도 계산의 관찰시간은 표본 수 ÷ 표본화율임.
- analysis에는 자극 전 구간이 포함됨. n2/theta는 시간창 이름이며 N2 진폭이나 theta power 측정값이 아님.

## 지표 정의

- 동일 참가자·조건·시간창 안에서 시행별 관측량을 합쳐 계산함. 시행별 평균의 단순 평균이 아님.
- `n_state_samples`: 해당 상태로 분류된 표본 수임.
- `coverage`: 해당 상태 표본 수 ÷ 전체 분류된 표본 수임. A–E의 합은 분류된 표본이 있을 때 1임.
- `coverage_all_samples`: 해당 상태 표본 수 ÷ 미분류까지 포함한 전체 표본 수임.
- `mean_duration_observed_ms`: 시간창 내부에서 관찰된 해당 상태의 연속 구간 길이 평균임. 시간창에 걸친 구간은 창 안에 남은 부분만 포함되므로, 원래 전체 지속시간의 추정값으로 해석할 수 없음.
- `occurrence_observed_per_s`: 창 안에 나타난 해당 상태 연속 구간 수 ÷ 분류된 총 관찰시간(초)임. 창 시작 이전에 시작된 구간도 창에 걸쳐 있으면 1개로 계산함. 새로 시작한 상태의 빈도와 구별됨.
- `n_window_clipped_runs`: 연속 구간이 시간창 밖으로 이어져 잘린 구간 수임.
- `n_unknown_edge_runs`: 전체 epoch 경계 또는 미분류 구간에 인접해 전체 시작/끝을 확인할 수 없는 구간 수임. 잘린 구간 수와 중복될 수 있음.
- `mean_duration_complete_ms`: 전체 연속 구간이 시간창 안에 있고, 양쪽에 다른 유효 상태가 확인되는 구간만 이용한 보조 평균임. `n_complete_runs`를 함께 제공함. 짧은 창에서는 긴 구간이 제외되므로 편향 없는 보정값을 뜻하지 않음.
- `gev`: 해당 상태의 Σ(GFP² × 배정된 템플릿과의 공간 상관계수²) ÷ 시간창 전체의 ΣGFP²임. 분모에는 미분류 표본도 포함하며 pycrostates 0.6.1의 정의를 따름. 시행별 GEV의 단순 평균이 아님.
- 단위는 duration=ms, occurrence=구간/초, coverage·GEV·transition probability=0~1 비율임. 백분율로 저장한 값이 아님.
- 상태가 없으면 coverage·occurrence·GEV의 분자가 0임. 평균 지속시간은 NaN임. 해당 지표의 분모가 0이면 NaN임.

## 전이 정의

- 같은 시행의 인접 표본 두 개가 모두 시간창 안에 있고, 서로 다른 유효 상태일 때만 전이로 계산함.
- A→A 같은 자기 전이, 서로 다른 시행 사이 전이, 미분류(-1)를 건너뛴 전이는 포함하지 않음.
- `transition_probability` = 해당 from→to 전이 수 ÷ from 상태에서 다른 유효 상태로 나간 총 전이 수임.
- from 상태에서 나간 전이가 없으면 행 전체 확률이 NaN임. 전이가 있는 행의 자기 전이 확률은 0임.
- A–E 전체 5×5 행렬을 보존함. C→E, E→C도 같은 정의로 포함됨. C/E 두 상태만으로 다시 정규화한 확률이 아님.
- `ce_transitions.csv`는 전체 전이 표에서 C→E, E→C 행만 복사한 편의 파일임.

## 출력 파일

| 파일 | 내용 |
|---|---|
| condition_metrics.csv | 참가자 × 조건 × 시간창 × 상태의 지표·분모·구간 수임 |
| condition_features_wide.csv | 참가자당 한 행인 조건별 지표 표임 |
| conflict_differences.csv | 동일 참가자의 Incongruent − Congruent 지표 차이임. 비율 차이도 0~1 척도이며 %p가 아님 |
| transition_probabilities.csv | 참가자 × 조건 × 시간창 × from × to의 전이 수·확률임 |
| ce_transitions.csv | C→E와 E→C 행만 선택한 전이 표임 |
| condition_window_qc.csv | 시행 수, 유효/미분류 표본 수, 관찰시간, GEV 분모, 전이 수임 |
| state_probabilities_K5.npz | 참가자 × 조건 × 상태 × 시간의 기존 확률 및 분모, 조건별 시행 수, 메타데이터임 |
| input_manifest.csv | 원본 시행별 NPZ 위치·SHA-256 및 시행 수임 |
| summary_metrics.json | 완료 여부, 참가자·시행 수, 검증 결과, 출력 행 수임 |
| METHODS_KR.md | 이 정의 문서임 |
| run_condition_metrics.py | 계산에 사용한 코드 사본임 |
| condition_metrics_review.zip | 위 파일 묶음임. 원본 labels 폴더의 시행별 NPZ는 포함하지 않음 |

- CSV의 NaN은 0이 아니라 정의 불가/관측 없음임. 분석 시 지표별 유효 참가자 수를 확인해야 함.
- `probabilities`는 각 시점에서 분류된 시행 수를 분모로 계산한 기존 확률임. 분모가 시점에 따라 다르면 시간평균 확률과 pooled coverage가 다를 수 있음.
- 시행 순서와 상태열은 원본 `reextracted_K5_full/labels/<subject_id>.npz`에 보존됨. 순열·surrogate 분석을 위한 팀 전달 시 해당 labels 폴더도 함께 전달해야 함.
- 입력 NPZ는 읽기만 함. 모든 대상자의 참조 확률·시행 수·라벨·GEV 입력 검증을 통과한 뒤 별도 폴더에 출력을 저장함.
- Windows/OneDrive에서 폴더 이름 변경이 차단되는 경우를 피하도록, 출력 폴더에 파일을 직접 저장함. ZIP 저장까지 성공한 후 summary_metrics.json을 마지막으로 기록함.
- 최종 완료 기준은 summary_metrics.json의 PASS와 터미널의 CONDITION_METRICS_PASS임. 이 기준을 충족하지 못한 출력 폴더는 저장이 완료되지 않은 상태임.
- 같은 출력 폴더가 이미 있으면 새 시간 표시가 붙은 폴더를 사용함.
- 이 코드의 실제 데이터 사전 검증 범위는 sub-P001 1명임. 137명 검증 여부는 사용자의 실행 후 summary_metrics.json으로 확인하는 방식임.

## 근거

- [역할 분담 문서](https://drive.google.com/file/d/1RcdT_T4X4o6kWHO4Hwcab-h_H0E3L45q/view)에 조건별 지표·시간별 확률·상태열 추출 요청이 명시됨.
- 시간창은 재시작 묶음의 config.yaml, 참가자와 참조 확률은 reference 폴더를 사용함.
- [기존 S4 코드](https://drive.google.com/file/d/1Vjo_RBqNeW-mf7iAjvnGBi5eDzER426h/view)와 [기존 확률 결과](https://drive.google.com/file/d/1Plx-eBkO6Bbjm2jru9mKcF-ccsG4qeYz/view)가 재현 검증의 기준임.
- [pycrostates EpochsSegmentation 문서](https://pycrostates.readthedocs.io/en/stable/api/generated/pycrostates.segmentation.EpochsSegmentation.html)의 시행 경계 주의사항을 반영함. 시간창 경계 진단과 분모 0의 NaN 처리는 본 추출 코드에서 명시한 처리 기준임.
"""


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_npz(path):
    with np.load(path, allow_pickle=False) as file:
        return {key: file[key] for key in file.files}


def ratio(a, b):
    return float(a / b) if b > 0 else float("nan")


def validate_checkpoint(p, sid, reference, index, qc):
    require(str(p["subject_id"].item()) == sid, f"{sid}: wrong subject_id")
    require(p["state_names"].tolist() == STATES, f"{sid}: unexpected state order")
    require(p["condition_names"].tolist() == CONDITIONS and p["condition_codes"].tolist() == [1, 2],
            f"{sid}: unexpected condition mapping")
    labels, times = p["labels_full"], p["times_ms_full"]
    require(labels.ndim == 2 and labels.shape[1] == times.size, f"{sid}: invalid labels shape")
    require(np.issubdtype(labels.dtype, np.integer) and np.isin(labels, [-1, 0, 1, 2, 3, 4]).all(),
            f"{sid}: invalid labels")
    require(times.shape == (875,) and np.allclose(times, np.arange(-1000, 2500, 4), rtol=0, atol=1e-8),
            f"{sid}: unexpected full epoch time axis")
    for key in ["trial_condition", "trial_row_zero_based", "trial_rt_ms"]:
        require(p[key].shape == (labels.shape[0],), f"{sid}: invalid {key} shape")
    trial_rows = p["trial_row_zero_based"]
    require(np.issubdtype(trial_rows.dtype, np.integer) and (trial_rows >= 0).all()
            and (np.diff(trial_rows) > 0).all(), f"{sid}: invalid trial row order")
    require(np.isfinite(p["trial_rt_ms"]).all() and ((p["trial_rt_ms"] >= 150) & (p["trial_rt_ms"] <= 1500)).all(),
            f"{sid}: invalid retained RT")
    require(np.isin(p["trial_condition"], [1, 2]).all(), f"{sid}: invalid trial condition")
    counts = np.array([np.sum(p["trial_condition"] == c) for c in [1, 2]])
    require(np.array_equal(counts, p["n_trials"]) and np.array_equal(counts, reference["n_trials"][index]),
            f"{sid}: trial counts differ from reference")
    require(qc["status"] == "PASS" and qc["subject_id"] == sid and all(qc["checks"].values()),
            f"{sid}: extraction QC is not PASS")
    require([qc["n_congruent"], qc["n_incongruent"]] == counts.tolist(), f"{sid}: QC trial counts differ")
    metadata = json.loads(p["metadata_json"].item())
    require(metadata["schema"] == "simon_conflict_restart_v1" and metadata["gfp_squared_unit"] == "V^2",
            f"{sid}: unknown checkpoint schema or GFP units")
    require(metadata["input_sha256"] == qc["input_sha256"], f"{sid}: QC input hashes differ")
    gfp, corr = p["gfp_squared_full_v2"], p["assigned_spatial_correlation_squared_full"]
    require(gfp.shape == labels.shape and corr.shape == labels.shape, f"{sid}: GEV array shape mismatch")
    require(np.isfinite(gfp).all() and (gfp >= 0).all(), f"{sid}: invalid GFP squared")
    active = (labels >= 0) & (gfp > 0)
    require(np.isfinite(corr[active]).all() and ((corr[active] >= 0) & (corr[active] <= 1)).all(),
            f"{sid}: invalid correlation squared")
    require(np.isnan(corr[labels < 0]).all(), f"{sid}: unlabeled correlations must be NaN")
    crop = (times >= -200) & (times <= 800)
    require(np.array_equal(times[crop], p["times_ms"]) and np.array_equal(p["times_ms"], reference["times_ms"]),
            f"{sid}: analysis time axis differs from reference")
    require(p["probabilities"].shape == (2, 5, 251) and p["probabilities_all_trials"].shape == (2, 5, 251)
            and p["n_labeled"].shape == (2, 251), f"{sid}: probability array shape mismatch")
    for ci, condition in enumerate([1, 2]):
        lab = labels[p["trial_condition"] == condition][:, crop]
        state_counts = np.stack([np.sum(lab == k, axis=0) for k in range(5)])
        n_labeled = np.sum(lab >= 0, axis=0)
        probabilities = np.divide(state_counts, n_labeled, out=np.full(state_counts.shape, np.nan), where=n_labeled > 0)
        require(np.array_equal(n_labeled, p["n_labeled"][ci]), f"{sid}: label denominator mismatch")
        for key, reconstructed in [("probabilities", probabilities), ("probabilities_all_trials", state_counts / counts[ci])]:
            require(np.allclose(reconstructed, p[key][ci], rtol=0, atol=1e-12, equal_nan=True),
                    f"{sid}: {key} inconsistent with trial labels")
            require(np.allclose(p[key][ci], reference[key][index, ci], rtol=0, atol=1e-10, equal_nan=True),
                    f"{sid}: {key} differs from reference")
    require(np.array_equal(p["n_labeled"], reference["n_labeled"][index]), f"{sid}: reference denominator mismatch")
    diff = np.abs(p["probabilities"] - reference["probabilities"][index])
    return metadata, float(np.max(diff[np.isfinite(diff)])) if np.isfinite(diff).any() else 0.0


def window_metrics(labels, gfp, corr, times, bounds):
    """Pool trials without joining their runs; return state rows, transitions, QC."""
    selected = np.flatnonzero((times >= bounds[0]) & (times <= bounds[1]))
    require(selected.size > 0 and (np.diff(selected) == 1).all(), "Empty/noncontiguous window")
    lo, hi = int(selected[0]), int(selected[-1] + 1)
    lab, g, r = labels[:, lo:hi], gfp[:, lo:hi], corr[:, lo:hi]
    n_valid, n_total = int(np.sum(lab >= 0)), int(lab.size)
    state_samples = np.array([np.sum(lab == s) for s in range(5)], dtype=np.int64)
    observed, complete = [[] for _ in STATES], [[] for _ in STATES]
    clipped = np.zeros(5, dtype=np.int64)
    unknown = np.zeros(5, dtype=np.int64)
    for trial in labels:
        starts = np.r_[0, np.flatnonzero(np.diff(trial) != 0) + 1]
        ends = np.r_[starts[1:], trial.size]
        for start, end in zip(starts, ends):
            state = int(trial[start])
            overlap = min(int(end), hi) - max(int(start), lo)
            if state < 0 or overlap <= 0:
                continue
            observed[state].append(overlap)
            is_clipped = start < lo or end > hi
            is_unknown = start == 0 or end == trial.size or trial[start - 1] < 0 or trial[end] < 0
            clipped[state] += int(is_clipped)
            unknown[state] += int(is_unknown)
            if not is_clipped and not is_unknown:
                complete[state].append(int(end - start))
    previous, following = lab[:, :-1], lab[:, 1:]
    changes = (previous >= 0) & (following >= 0) & (previous != following)
    counts = np.zeros((5, 5), dtype=np.int64)
    np.add.at(counts, (previous[changes], following[changes]), 1)
    outgoing = counts.sum(axis=1)
    probabilities = np.divide(counts, outgoing[:, None], out=np.full((5, 5), np.nan), where=outgoing[:, None] > 0)
    gev_denominator = float(g.sum())
    contributions = np.zeros(g.shape, dtype=float)
    active = (lab >= 0) & (g > 0)
    contributions[active] = g[active] * r[active]
    rows = []
    for s, name in enumerate(STATES):
        require(sum(observed[s]) == state_samples[s], f"Run accounting failed for {name}")
        rows.append({
            "state": name, "n_state_samples": int(state_samples[s]), "n_observed_runs": len(observed[s]),
            "mean_duration_observed_ms": float(np.mean(observed[s]) * 1000 / FS) if observed[s] else float("nan"),
            "occurrence_observed_per_s": ratio(len(observed[s]), n_valid / FS),
            "coverage": ratio(state_samples[s], n_valid), "coverage_all_samples": ratio(state_samples[s], n_total),
            "gev": ratio(contributions[lab == s].sum(), gev_denominator),
            "n_window_clipped_runs": int(clipped[s]), "n_unknown_edge_runs": int(unknown[s]),
            "n_complete_runs": len(complete[s]),
            "mean_duration_complete_ms": float(np.mean(complete[s]) * 1000 / FS) if complete[s] else float("nan"),
        })
    require(n_valid == state_samples.sum(), "Coverage accounting failed")
    require(np.allclose(probabilities[outgoing > 0].sum(axis=1), 1), "Transition row normalization failed")
    gev_sum = sum(row["gev"] for row in rows)
    require(gev_denominator == 0 or (-1e-12 <= gev_sum <= 1 + 1e-12), "GEV outside 0..1")
    qc = {"n_trials": int(lab.shape[0]), "requested_start_ms": bounds[0], "requested_end_ms": bounds[1],
          "actual_first_sample_ms": float(times[lo]), "actual_last_sample_ms": float(times[hi - 1]),
          "samples_per_trial": hi - lo, "sampled_duration_per_trial_s": (hi - lo) / FS,
          "n_total_samples": n_total, "n_labeled_samples": n_valid, "n_unlabeled_samples": n_total - n_valid,
          "labeled_time_s": n_valid / FS, "unlabeled_fraction": ratio(n_total - n_valid, n_total),
          "gev_denominator_v2": gev_denominator, "total_gev": gev_sum,
          "n_transitions": int(counts.sum()), "n_states_without_outgoing_transitions": int(np.sum(outgoing == 0))}
    return rows, counts, probabilities, qc


def write_csv(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--all", action="store_true", help="Process the fixed 137-person cohort.")
    selection.add_argument("--subjects", nargs="+", help="Optional pilot, e.g. sub-P001.")
    parser.add_argument("--input", type=Path, default=ROOT / "results/reextracted_K5_full")
    parser.add_argument("--output", type=Path, default=ROOT / "results/condition_metrics_K5")
    args = parser.parse_args()
    source, output = args.input.resolve(), args.output.resolve()
    require((ROOT / "reference/cohort_manifest.json").is_file(),
            "Place run_condition_metrics.py beside run_reextract.py, in the folder containing reference and config.yaml.")
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    require(cfg["simon_conditions"]["analysis_window_ms"] == WINDOWS["analysis"]
            and cfg["simon_conditions"]["windows_ms"] == {k: WINDOWS[k] for k in ["n2", "theta"]}
            and cfg["preprocessing"]["resample_hz"] == FS, "Time-window settings differ from archived config.")
    manifest_path = ROOT / "reference/cohort_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    cohort = {row["subject_id"]: row for row in manifest["subjects"]}
    reference_path = ROOT / "reference/seonwoo_state_probabilities.npz"
    reference = load_npz(reference_path)
    require(len(cohort) == 137 and list(cohort) == reference["subject_id"].tolist(), "Invalid fixed cohort")
    require(reference["state_names"].tolist() == STATES, "Invalid reference state order")
    ids = list(cohort) if args.all else args.subjects
    require(len(ids) == len(set(ids)) and not (set(ids) - set(cohort)), "Choose unique subject IDs from the fixed cohort")
    if args.all:
        extracted = json.loads((source / "summary_all.json").read_text(encoding="utf-8"))
        require(extracted["status"] == "PASS" and extracted["completed_subjects"] == 137
                and extracted["subject_ids"] == ids, "Full extraction summary is not a 137-subject PASS")
    if output.exists():
        output = output.with_name(output.name + "_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
    print("PROJECT:", ROOT, flush=True)
    print("SCRIPT_VERSION:", VERSION, flush=True)
    print("INPUT:", source, flush=True)
    print("REQUESTED_SUBJECTS:", len(ids), flush=True)
    rows, transitions, qc_rows, input_rows, wide_rows, differences = [], [], [], [], [], []
    curves = {key: [] for key in ["probabilities", "probabilities_all_trials", "n_labeled", "n_trials"]}
    signatures, largest_difference, trial_total = set(), 0.0, 0
    reference_indices = {sid: i for i, sid in enumerate(reference["subject_id"].tolist())}
    for number, sid in enumerate(ids, 1):
        input_path = source / "labels" / f"{sid}.npz"
        p = load_npz(input_path)
        qc_path = source / "qc" / f"{sid}.json"
        extraction_qc = json.loads(qc_path.read_text(encoding="utf-8"))
        metadata, difference = validate_checkpoint(p, sid, reference, reference_indices[sid], extraction_qc)
        require(p["n_trials"].tolist() == [cohort[sid]["n_congruent"], cohort[sid]["n_incongruent"]],
                f"{sid}: cohort manifest trial counts differ")
        signatures.add((metadata["pipeline_signature"], metadata["run_signature"], json.dumps(metadata["package_versions"], sort_keys=True)))
        require(len(signatures) == 1, "Mixed extraction pipelines or environments; check input checkpoints")
        largest_difference = max(largest_difference, difference)
        trial_total += int(p["n_trials"].sum())
        for key in curves:
            curves[key].append(p[key])
        input_rows.append({"subject_id": sid, "npz_relative_to_input": f"labels/{sid}.npz",
                           "sha256": digest(input_path), "extraction_fingerprint": str(p["fingerprint"].item()),
                           "n_congruent": int(p["n_trials"][0]), "n_incongruent": int(p["n_trials"][1])})
        wide = {"subject_id": sid, "n_congruent": int(p["n_trials"][0]), "n_incongruent": int(p["n_trials"][1])}
        subject_rows = {}
        for code, condition in enumerate(CONDITIONS, 1):
            mask = p["trial_condition"] == code
            labels = p["labels_full"][mask]
            gfp = p["gfp_squared_full_v2"][mask]
            corr = p["assigned_spatial_correlation_squared_full"][mask]
            for window, bounds in WINDOWS.items():
                base = {"subject_id": sid, "condition": condition, "window": window}
                state_rows, counts, probabilities, window_qc = window_metrics(labels, gfp, corr, p["times_ms_full"], bounds)
                qc_rows.append({**base, **window_qc})
                for row in state_rows:
                    rows.append({**base, **row})
                    subject_rows[(condition, window, row["state"])] = row
                    for metric in METRICS:
                        wide[f"{condition.lower()}_{window}_{metric}_{row['state']}"] = row[metric]
                for s, from_state in enumerate(STATES):
                    for t, to_state in enumerate(STATES):
                        transitions.append({**base, "from_state": from_state, "to_state": to_state,
                                            "n_transitions": int(counts[s, t]), "n_outgoing_from_state": int(counts[s].sum()),
                                            "transition_probability": float(probabilities[s, t])})
        for window in WINDOWS:
            for state in STATES:
                con = subject_rows[("Congruent", window, state)]
                inc = subject_rows[("Incongruent", window, state)]
                differences.append({"subject_id": sid, "window": window, "state": state,
                                    **{f"delta_{metric}": inc[metric] - con[metric] for metric in METRICS}})
        wide_rows.append(wide)
        print(f"PASS {sid}: conditions=2, windows=3, state_rows=30, transition_rows=150", flush=True)
    require(len(rows) == len(ids) * 30 and len(transitions) == len(ids) * 150, "Unexpected output row count")
    ce_rows = [r for r in transitions if (r["from_state"], r["to_state"]) in [("C", "E"), ("E", "C")]]
    tables = {"condition_metrics.csv": rows, "condition_features_wide.csv": wide_rows,
              "conflict_differences.csv": differences, "transition_probabilities.csv": transitions,
              "ce_transitions.csv": ce_rows, "condition_window_qc.csv": qc_rows, "input_manifest.csv": input_rows}
    summary = {"status": "PASS", "schema": VERSION, "created_utc": datetime.now(timezone.utc).isoformat(),
               "requested_subjects": len(ids), "completed_subjects": len(ids), "subject_ids": ids,
               "retained_trials": trial_total, "input_directory": str(source), "output_directory": str(output),
               "state_names": STATES, "condition_names": CONDITIONS, "windows_ms": WINDOWS,
               "row_counts": {name: len(table) for name, table in tables.items()},
               "max_abs_probability_difference": largest_difference,
               "all_input_reference_checks_passed": True, "all_metric_accounting_checks_passed": True,
               "undefined_transition_rows": sum(r["n_states_without_outgoing_transitions"] for r in qc_rows),
               "state_rows_without_complete_runs": sum(r["n_complete_runs"] == 0 for r in rows),
               "code_sha256": digest(Path(__file__)), "reference_sha256": digest(reference_path),
               "cohort_manifest_sha256": digest(manifest_path),
               "extraction_pipeline_signature": metadata["pipeline_signature"],
               "extraction_run_signature": metadata["run_signature"],
               "metric_environment": {"python": sys.version.split()[0], "numpy": np.__version__, "pyyaml": yaml.__version__},
               "notes": ["Duration and occurrence describe window-clipped observed segments; consult METHODS_KR.md.",
                         "No group tests or statistical significance claims are made.",
                         "Original trial-level labels remain in the input labels directory, outside the review ZIP."]}
    # Do not rename the directory: Windows/OneDrive can lock a newly written
    # folder even after all Python file handles have been closed.
    # The external summary is written last, so an incomplete save has no PASS
    # summary. A rerun selects a new output folder instead of overwriting it.
    output.mkdir(parents=True, exist_ok=False)
    summary["output_write_mode"] = "direct_files_summary_last"
    summary_text = json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False)
    for name, table in tables.items():
        write_csv(output / name, table)
    (output / "METHODS_KR.md").write_text(METHODS, encoding="utf-8")
    shutil.copy2(Path(__file__), output / "run_condition_metrics.py")
    np.savez_compressed(output / "state_probabilities_K5.npz", subject_id=np.asarray(ids), state_names=np.asarray(STATES),
                        condition_names=np.asarray(CONDITIONS), condition_codes=np.asarray([1, 2]), times_ms=reference["times_ms"],
                        metadata_json=reference["metadata_json"],
                        export_metadata_json=np.asarray(json.dumps({"schema": VERSION, "source": str(source), "subject_ids": ids})),
                        **{key: np.stack(values) for key, values in curves.items()})
    filenames = list(tables) + ["METHODS_KR.md", "run_condition_metrics.py", "state_probabilities_K5.npz"]
    with zipfile.ZipFile(output / "condition_metrics_review.zip", "w", zipfile.ZIP_DEFLATED) as bundle:
        for name in filenames:
            bundle.write(output / name, arcname=name)
        bundle.writestr("summary_metrics.json", summary_text)
    (output / "summary_metrics.json").write_text(summary_text, encoding="utf-8")
    print(f"CONDITION_METRICS_PASS: {len(ids)} subjects", flush=True)
    print("RETAINED_TRIALS:", trial_total, flush=True)
    print("METRIC_ROWS:", len(rows), flush=True)
    print("TRANSITION_ROWS:", len(transitions), flush=True)
    print("SUMMARY:", output / "summary_metrics.json", flush=True)
    print("REVIEW_ZIP:", output / "condition_metrics_review.zip", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print("CONDITION_METRICS_ERROR:", type(error).__name__, str(error), flush=True)
        raise SystemExit(1)
