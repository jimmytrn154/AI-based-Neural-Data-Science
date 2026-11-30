# P2.8 Rest alpha control — Seonwoo Kim

- 확인 순서: `04_docs/REPORT_KR.md` → `03_results/figures` → `03_results/tables`임.
- `01_data`: 실제 사용한 149명×64채널 PSD, 기준 분석 CSV, 원자료 출처·해시임.
- `02_code`: PSD 추출, 스펙트럼 적합, 통계, 민감도, 검증, 그림·문서 생성 코드임.
- `03_results`: EEG 스펙트럼 특성, 통제 전후 통계, 표본 명단, 중간값, 검증 결과 및 그림임.
- `04_docs`: 한국어·영어 결과 보고서, 방법, 데이터 사전, 팀 전달 안내, GitHub 원문 스냅샷임.
- 각 Figure 폴더에는 PNG 1개, Edge에서 열 수 있는 독립 HTML 1개, 동일 내용을 담은 한·영 Word 1개가 있음. 그림 내부에는 그래프·제목·축·범례만 포함함.
- 원 EEG 약 3.09 GB는 중복 수록하지 않음. 실제 사용한 분석용 PSD 데이터가 포함되어 통계·그림의 재현이 가능함. 원 EEG 재추출은 출처 명세와 Drive 자료 이용이 필요함.
- 핵심: 주 분석에서 N2 ΔC 집단 차이(q=.0068), C 시간창×집단 효과(q=.0031), Rest E 집단 차이(q=.0081)가 확인됨. 일부 민감도 설정은 q≥.05이므로 모든 결과가 모든 설정에서 유지된다는 결론은 아님.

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
