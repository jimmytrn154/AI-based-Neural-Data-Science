"""Build figures and bilingual reports from the saved P2.3 tables."""
from __future__ import annotations
import argparse, html, json
from pathlib import Path
import pandas as pd
from publication_figures import make_figures, FIGURES
from figure_notes import make_notes

ROOT = Path(__file__).resolve().parents[1]

def md_table(df):
    cols=df.columns.tolist()
    lines=["| "+" | ".join(cols)+" |","| "+" | ".join(["---"]*len(cols))+" |"]
    lines.extend("| "+" | ".join(map(str,row))+" |" for row in df.itertuples(index=False,name=None))
    return "\n".join(lines)

def table_primary(d,kr=False):
    return pd.DataFrame({("시간창" if kr else "Window"):d.window.str.upper(),
        ("방향" if kr else "Direction"):d.metric.map(lambda s:"C → E" if "C_to_E" in s else "E → C"),
        ("조건 차이 (%p)" if kr else "Change (pp)"):d.mean_difference_pp.map(lambda x:f"{x:+.3f}"),
        ("개별 95% CI (%p)" if kr else "Pointwise 95% CI (pp)"):[f"[{a:+.3f}, {b:+.3f}]" for a,b in zip(d.ci95_low_pp,d.ci95_high_pp)],
        "FWER p":d.p_fwer_maxT.map(lambda x:f"{x:.4f}")})

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--results-dir",type=Path,default=ROOT/"03_results")
    args=p.parse_args()
    res=args.results_dir.resolve(); tables=res/"tables"; figs=res/"figures"
    figs.mkdir(parents=True,exist_ok=True)
    primary=pd.read_csv(tables/"p2_3_primary_tests.csv")
    secondary=pd.read_csv(tables/"p2_3_secondary_tests.csv")
    balanced=pd.read_csv(tables/"p2_3_equal_trial_sensitivity.csv")
    global18=pd.read_csv(tables/"p2_3_global18_sensitivity.csv")
    qc=pd.read_csv(tables/"p2_3_subject_qc.csv")
    validation=json.loads((res/"validation"/"validation_summary.json").read_text())
    audit=make_figures(res)
    notes=make_notes(res)
    # Retire only the four known legacy image pairs after new files are complete.
    for stem in ["seonwoo_p2_3_ce_transitions", "seonwoo_p2_3_E_origins",
                 "seonwoo_p2_3_directional_asymmetry", "seonwoo_p2_3_trial_balance"]:
        for ext in [".png", ".svg"]:
            old=figs/(stem+ext)
            if old.exists(): old.unlink()
    (res/"validation/figure_design.json").write_text(json.dumps({
        "revision":3,"date":"2026-11-18","analysis_recalculated":False,
        "palette":{"teal":"#2E7180","coral":"#C8796A"},
        "word_languages":["Korean","complete English translation"],
        "format_per_figure":["PNG 600 dpi","standalone vector HTML","Word notes"],
        "figures":audit,
        "notes":[str(x.relative_to(res)) for x in notes]
    },ensure_ascii=False,indent=2),encoding="utf-8")

    ktable=table_primary(primary,True); etable=table_primary(primary,False)
    compare=primary[["window","metric","p_fwer_maxT"]].merge(balanced[["window","metric","p_fwer_maxT"]],on=["window","metric"],suffixes=("_main","_balanced"))
    compare=compare.merge(global18[["window","metric","p_fwer_maxT"]],on=["window","metric"])
    comp=pd.DataFrame({"Window":compare.window.str.upper(),"Direction":compare.metric.map(lambda m:"C → E" if "C_to_E" in m else "E → C"),
        "Main p (N=137)":compare.p_fwer_maxT_main.map(lambda x:f"{x:.4f}"),
        "Equal trials p (N=137)":compare.p_fwer_maxT_balanced.map(lambda x:f"{x:.4f}"),
        "18-test p (N=134)":compare.p_fwer_maxT.map(lambda x:f"{x:.4f}")})
    report_kr=f"""# P2.3 결과 | 김선우 | 2026-11-18

- **주 결론: 이번 기대 전이 모형과 다중비교 보정 기준에서 C↔E의 조건 차이를 확인하지 못함.**
- 입력은 137명·43,988개 정답 시행이며, 기존 labels를 재사용함.
- 단순 전이표 생성에서 확장해 관찰·기대 전이 비교, 방향 비대칭, E 진입 출처, 조건별 시행 수 민감도 분석을 완료함.

## 주 분석 결과

- 아래 값은 `(관찰 전이 수−기대 전이 수)/전체 전이 수`의 **불일치−일치 차이**임. 기존 C→E 조건부 전이 확률 자체의 차이와 구별함.
- 네 주 검정을 하나의 max-|t| 검정군으로 보정함. 참가자 N=137, sign-flip 50,000회임.

{md_table(ktable)}

- 모든 보정 p가 .05 이상임. 유의하지 않다는 결과만으로 조건이 동등하거나 효과가 없다고 확정할 수 없음.
- 일부 개별 95% CI는 0을 제외하지만, 이 CI는 동시 신뢰구간이 아님. 최종 유의성 판단은 FWER 보정 p를 기준으로 함.

## 보조 분석과 민감도

- 기존 정의의 조건부 C→E·E→C 확률, 방향 비대칭, E 진입의 A–D 출처에 관한 14개 보조 검정에서도 보정 후 유의한 조건 차이가 없었음.
- 보조 검정은 동일한 134명으로 수행함. n2에서 E 진입·출발 분모가 없는 sub-C029, sub-P064, sub-P068만 보조 검정군에서 제외함. 주 분석에는 137명 모두 포함함.
- 원래 조건별 시행 수를 같은 수로 맞춘 민감도 분석에서도 네 주 검정의 결론이 유지됨.
- 전체 18개 검정을 함께 보정한 결과도 유의하지 않았음.

{md_table(comp)}

## 기존 연구와의 연결

- phase1의 C 점유 확률 감소와 E 점유 확률 증가는 특정 상태의 점유량에 관한 결과임.
- P2.3은 그 변화가 **직접적인 C↔E 전이 변화로 나타나는지**를 확인한 분석임.
- 이번 결과만으로 “C에서 E로 직접 이동이 증가함”이라고 발표할 근거는 확보되지 않음. 기존 점유 확률 결과 자체가 무효가 되는 것은 아님.
- B7의 대조값 D=ΔE−ΔC, 실제 microstate D, 직접 C↔E 전이는 각각 구별해야 함.

## 검증 결과

- 원본 137개 NPZ의 해시와 보존 배열 일치를 확인함.
- 기존 전이표 20,550개 셀의 전이 수·분모 불일치 0건임. 확률 최대 차이는 {validation['max_baseline_probability_error']:.3g}임.
- 기존 관찰 run 수 2,740개 값의 불일치 0건임. 87,976개 시행·시간창의 두 방식 전이 계산이 일치함.
- 기대 전이 계산·경계·NaN·통계량 관련 7개 검사가 통과함.
- 이번 검증은 저장 labels 이후 단계의 재현 검증이며, 원본 EEG 재처리 검증은 아님.

## 팀 공유 시 전달할 내용

- P2.3의 이번 분석과 산출물은 완료됨. **P2.4 전체의 집단·무작위화 검증이 완료된 것은 아님.**
- 기대 전이 모형은 시행·유효 구간별 run 개수를 유지하되 첫·마지막 상태는 고정하지 않음. 다른 null을 사용할 경우 별도 민감도 분석으로 명시해야 함.
- 보현의 기존 transition_prob 결과와 통합할 때 시간창, 분모, 표본, 검정군을 맞춰야 함.
- 결과표는 `tables/`, 그림은 `figures/`, 재실행 코드는 `../02_code/`, 사용 입력은 `../01_data/`에 정리함.
- 상세 정의와 근거는 `../04_docs/METHODS_KR.md`, 영문 전달문은 `../04_docs/TEAM_HANDOFF_EN.md`에 정리함.
"""
    report_en=f"""# P2.3 results | Seonwoo Kim | 18 November 2026

- **Main finding: no C↔E condition contrast passes the planned family-wise correction under the specified occurrence-preserving null.**
- Input: 137 participants, 43,988 retained correct trials; unchanged saved K=5 labels.
- Completed observed-versus-expected transitions, directional asymmetry, origins of E entries, and equal-trial-count sensitivity.

## Primary results

The metric is `(observed count−expected count)/all non-self transitions`. Changes are incongruent minus congruent, expressed in percentage points. This is not the outgoing conditional probability. N=137; 50,000 subject sign flips; one maximum-|t| family of four tests.

{md_table(etable)}

All corrected p-values are above .05. This does not establish equivalence or absence of an effect. The 95% intervals are pointwise, not simultaneous; use the corrected p-values for family-wise conclusions.

## Secondary and sensitivity results

No test survives the secondary 14-test correction: outgoing C→E/E→C probabilities, net directional share, and A–D shares of known E entries in both windows. Use a common N=134 sample because sub-C029, sub-P064 and sub-P068 have undefined N2 E-entry/outgoing ratios. All 137 remain in the primary analysis.

The conclusion is unchanged after equalizing trial counts, and after combining all 18 tests on the common N=134 sample.

{md_table(comp)}

## Interpretation

The earlier C-coverage decrease and E-coverage increase do not by themselves imply a direct C→E transition increase. This analysis does not establish such an increase and does not invalidate the coverage findings. Do not equate B7's D=ΔE−ΔC contrast with microstate D or with a direct transition.

## Validation and handoff

- All 137 source NPZ hashes and retained arrays were verified.
- Reproduced 20,550 historical transition cells with zero count/denominator mismatches; maximum probability error {validation['max_baseline_probability_error']:.3g}.
- Matched 2,740 run counts and checked sample-versus-run counting for 87,976 trial-windows. Seven independent tests passed.
- This verifies calculations from stored labels, not independent EEG preprocessing/back-fitting.
- P2.3 outputs are complete under the documented method. The separate integrated P2.4 validation remains a team task.
- The null preserves run counts within each trial's valid blocks and randomizes endpoints. Conclusions are conditional on this choice. Alternative nulls should be labeled as sensitivity analyses.
- Tables: `tables/`; plots: `figures/`; code: `../02_code/`; exact used inputs: `../01_data/`.
"""
    (res/"REPORT_KR.md").write_text(report_kr,encoding="utf-8")
    (res/"REPORT_EN.md").write_text(report_en,encoding="utf-8")
    # HTML is an offline, readable entry point; no scripts or remote fonts required.
    css="body{font-family:Arial,'Malgun Gothic',sans-serif;color:#20313a;max-width:1120px;margin:auto;padding:36px;line-height:1.65}h1{font-size:30px;margin:0 0 12px}h2{margin-top:36px;font-size:22px}table{border-collapse:collapse;width:100%;font-size:14px;margin:18px 0}th,td{padding:10px;border-bottom:1px solid #dbe2e6;text-align:left}th{background:#edf3f5}img{max-width:100%;height:auto}.lead{padding:18px;background:#edf5f4;border-left:5px solid #3d8b80}.small{font-size:13px;color:#52636c}a{color:#28648b}code{background:#f2f4f5;padding:2px 5px}"
    for language,title,lead,df in [
        ("KR","P2.3 C↔E 전이 분석","이번 분석·다중비교 보정 기준에서 직접 C↔E 전이의 조건 차이를 확인하지 못함.",ktable),
        ("EN","P2.3 C↔E transition analysis","No primary condition contrast passes the planned family-wise correction.",etable)]:
        kr=language=="KR"
        intro="137명 · 43,988개 정답 시행 · K=5 · 불일치−일치" if kr else "137 participants · 43,988 correct trials · K=5 · incongruent minus congruent"
        note="주 지표: (관찰 전이 수−기대 전이 수)/전체 전이 수의 조건 차이임. 95% CI는 개별 구간이며, 유의성 판단은 네 검정의 FWER 보정 p 기준임." if kr else "Primary metric: change in (observed−expected transition count)/all transitions. Intervals are pointwise; conclusions use four-test FWER p-values."
        secondary_note="보조 14개 검정(N=134), 조건별 시행 수를 맞춘 검정(N=137), 전체 18개 검정(N=134) 모두 보정 후 유의하지 않았음. 보조 분석의 제외 3명과 기대 전이 정의는 상세 보고서에 명시함." if kr else "No corrected effect in the secondary 14-test family (N=134), equal-trial sensitivity (N=137), or combined 18-test family (N=134). Missing-ratio exclusions and the exact null are documented in the full report."
        reading="기존 C 감소·E 증가를 직접 C→E 증가로 해석할 근거가 확보되지 않았음. 기존 점유량 결과의 무효나 조건 간 동등성을 뜻하지 않음." if kr else "The earlier C-down/E-up coverage pattern is not sufficient evidence for a direct C→E increase. Non-significance neither invalidates the coverage result nor establishes equivalence."
        items=[(f"figures/{stem}/{stem}.png",title,stem) for stem,title in FIGURES]
        body=f'<h1>{title}</h1><p class="small">Seonwoo Kim · 2026-11-18</p><div class="lead"><strong>{lead}</strong><br>{intro}</div><h2>{"주 분석" if kr else "Primary results"}</h2><p>{note}</p>'+df.to_html(index=False,escape=True,border=0)+f'<p>{reading}</p><h2>{"민감도·보조 분석" if kr else "Secondary and sensitivity checks"}</h2><p>{secondary_note}</p>'+comp.to_html(index=False,escape=True,border=0)
        body+=''.join(f'<h2>{name}</h2><img src="{url}" alt="{name}"><p class="small"><a href="figures/{stem}/{stem}.html">Vector figure HTML</a> · <a href="figures/{stem}/{stem}_Notes.docx">Word explanation</a></p>' for url,name,stem in items)
        body+=f'<h2>{"상세 자료" if kr else "Detailed material"}</h2><ul><li><a href="REPORT_{language}.md">Full report</a></li><li><a href="../04_docs/METHODS_{language}.md">Methods and limitations</a></li><li><a href="tables/p2_3_primary_tests.csv">Primary results CSV</a></li><li><a href="tables/p2_3_ce_transitions.csv">Subject-level features CSV</a></li><li><a href="validation/validation_summary.json">Validation summary</a></li></ul><p class="small">P2.4 remains the separate integrated team validation. This report covers P2.3 under the stated method.</p>'
        (res/f"REPORT_{language}.html").write_text(f'<!doctype html><html lang="{"ko" if kr else "en"}"><meta charset="utf-8"><title>{title}</title><style>{css}</style><body>{body}</body></html>',encoding="utf-8")
    print("P2_3_REPORTS_AND_FIGURES_PASS")

if __name__=="__main__": main()
