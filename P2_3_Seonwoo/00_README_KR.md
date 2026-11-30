# P2.3 팀 공유 묶음 — 김선우

- **2026년 11월 18일 시행별 라벨 전달 수정본임.** 보현·Chuong은 `04_docs/TRIAL_SEQUENCES_README_KR.md` 또는 영문판을 먼저 확인하면 됨.
- 핵심 파일은 `03_results/features/p2_3_trial_label_sequences.csv`임. **137명·43,988개 시행·11,040,988개 표본 행**을 포함함.
- `p2_3_trial_index.csv`로 원본 시행표·NPZ·큰 CSV의 행을 연결할 수 있음. 데이터·코드·결과·설명 문서의 기존 최상위 폴더 구성을 유지함.
- 원본 TSV 137개와 EEG 시행 제외·시간축 메타데이터 137개를 추가함. 생성·검증 코드는 `02_code/export_trial_sequences.py`, 읽기 예시는 `trial_sequence_loader.py`임.
- Figure Word 네 개를 각각 한국어 3쪽·영어 3쪽으로 다시 작성함. 용어·분모·계산 예시·실제 결과·해석 범위를 같은 내용으로 설명함. PNG·HTML과 기존 통계값은 유지함.
- 검증 결과는 `03_results/validation/trial_sequence_validation.json`, 파일 보존 검사는 `package_validation.json`, 팀원별 필수 파일은 `04_docs/RECIPIENT_FILES.csv`임.

## 새 CSV 재생성과 검증

```sh
python -m pip install -r 02_code/requirements.txt
python 02_code/export_trial_sequences.py --output-dir reproduced_export
python 02_code/trial_sequence_loader.py --subject sub-C001
```

- 성공 문구는 `P2_3_TRIAL_SEQUENCE_EXPORT_AND_VALIDATION_PASS`임. 이 ZIP만으로 실행할 수 있음.
- `trial`은 원본 TSV의 0기반 행, `sample`은 전체 epoch의 0기반 표본 200~450임. −1과 시행 경계를 유지해야 함.
- 정답 시행만 포함하므로 P2.5의 정답·오답 비교에 필요한 오답 라벨은 별도 추출이 필요함.

## 기존 분석 사용 안내


- **먼저 `03_results/REPORT_KR.html`을 열면 됨.** 코드를 실행하지 않아도 결과표와 그래프를 확인할 수 있음.
- 영문 설명은 `03_results/REPORT_EN.html`, 간단한 팀 전달문은 `04_docs/TEAM_HANDOFF_EN.md`에 있음.
- 분석 범위는 P2.3의 직접 C↔E 전이임. P2.8이나 P2.4 전체의 완료를 뜻하지 않음.

## 폴더 구분

| 폴더 | 담긴 내용 | 사용하는 목적 |
|---|---|---|
| `01_data` | 137명의 시행별 labels, 조건·시간 정보, 기존 비교표, 입력 해시 | 실제 사용 데이터를 확인하고 분석을 재현함 |
| `02_code` | 입력 준비, 전이 계산, 통계검정, 그림·보고서 생성, 검증 코드 | 어떤 계산을 수행했는지 확인하고 다시 실행함 |
| `03_results` | 한영 결과 보고서, CSV 결과표, figure별 PNG·HTML·Word, 검증 결과 | 연구 결과를 확인하고 팀 발표·후속 분석에 사용함 |
| `04_docs` | 한영 방법 설명, 변수 안내, 팀 전달문, GitHub 문서 사본 | 정의·분모·표본·검정군·한계를 확인함 |

## 이번 분석의 결론

- 137명·43,988개 정답 시행의 원래 상태열을 사용함.
- 상태 출현량을 유지한 기대 전이와 비교한 **네 주 검정 모두 FWER .05 기준을 통과하지 못함.**
- 조건별 시행 수를 맞춘 민감도 분석에서도 같은 결론임.
- 이 결과만으로 직접 C→E 증가를 주장할 수 없음. 기존 C 감소·E 증가의 점유 확률 결과를 무효화하거나, 두 조건의 동등성을 입증하는 결과는 아님.
- 기존 전이표 20,550개 셀의 전이 수·분모를 모두 재현함. 확률 최대 차이는 1.11×10⁻¹⁶임.
- 최초 ZIP의 독립 재실행에서 9개 결과 CSV와 2개 중간 NPZ의 모든 배열이 일치함. 이번 개정은 원본과 대조한 시행별 CSV·시행 색인표·검증 입력을 추가하고 Word 해설을 확장한 것임. 기존 라벨·통계값·PNG·HTML은 유지함. 검증 기록은 `03_results/validation/package_validation.json`에 있음.

## 논문용 figure 구성

- `03_results/figures` 아래에 4개 figure 폴더가 있으며, 각 폴더에는 PNG 1개·HTML 1개·Word 1개만 포함됨.
- PNG는 흰 배경의 600dpi 이미지임. 그림에는 제목·축·범례·수치만 있으며 설명 문장과 통계 해설은 제외함.
- HTML은 Microsoft Edge에서 바로 열 수 있는 단독 파일이며, 내부 벡터 그래프로 확대해도 선과 글자가 선명함.
- 각 `_Notes.docx`에는 그래프 읽는 법·주요 수치·시사점·해석의 한계·영문 figure caption이 포함됨.
- Figure 1은 C↔E 조건 차이, Figure 2는 E 진입 출처, Figure 3은 방향 비대칭, Figure 4는 시행 수 민감도임.

## 권장 읽는 순서

1. `03_results/REPORT_KR.html` 또는 `REPORT_EN.html`에서 결론과 그림을 확인함.
2. `03_results/tables/p2_3_primary_tests.csv`에서 주 분석 수치를 확인함.
3. `04_docs/METHODS_KR.md` 또는 `METHODS_EN.md`에서 기대 전이·분모·보정 기준을 확인함.
4. `04_docs/TABLE_GUIDE_KR.md`에서 파일과 변수의 뜻을 확인함.
5. 재현이 필요하면 아래 명령을 실행함.

## 재실행 방법

- 이 ZIP만으로 P2.3을 재실행할 수 있음. 원본 EEG나 2개의 큰 이전 ZIP을 다시 받을 필요가 없음.
- ZIP 전체를 압축 해제한 뒤, 이 README가 있는 폴더에서 터미널을 열면 됨.
- 사용 환경은 Python 3.12.14이며 패키지 버전은 `02_code/requirements.txt`에 기록함.
- 패키지 설치에만 인터넷이 필요함. 분석 자체는 포함된 파일만 사용함.

```powershell
python -m pip install -r 02_code/requirements.txt
python 02_code/run_p2_3.py --output-dir reproduced_results
python 02_code/make_outputs.py --results-dir reproduced_results
```

- 성공하면 `P2_3_ANALYSIS_PASS`와 `P2_3_REPORTS_AND_FIGURES_PASS`가 출력됨.
- 새 결과는 `reproduced_results`에 생성되며, 전달된 `03_results`와 비교할 수 있음.
- 계산 핵심 검증만 실행하려면 `python 02_code/test_transition_core.py`를 사용하면 됨.
- 파일 누락·변경 여부는 `python 02_code/verify_package.py`로 확인하면 됨. `FILE_MANIFEST.csv`에는 파일별 SHA-256과 크기가 기록됨.

## 데이터 포함 범위

- `01_data/labels`에는 137명 전체의 원본 labels 배열과 시행·시간 정보가 포함됨. 원본에서 유지한 배열 값은 모두 동일함.
- 사용하지 않는 GFP·템플릿 상관 배열과 원본 EEG는 포함하지 않음. 따라서 이 묶음은 P2.3 재현용이며 EEG 전처리 재실행용은 아님.
- 입력 출처와 손실 없는 배열 복사 검증은 `01_data/provenance`에 기록함.
- 문서·변수명에 등장하는 이전 단계 명칭은 출처 기록임. 현재 결과는 P2.3으로 구분함.

## 팀 통합 시 주의할 정의

- 주 지표 `excess_share`는 `(관찰−기대 전이 수)/전체 비자기 전이 수`임.
- 기존 조건부 전이 확률은 `해당 전이 수/출발 상태에서 나간 전이 수`임. 분모가 서로 다름.
- 보조 검정의 N=134는 E 관련 분모가 없는 세 참가자를 공통 검정군에서 제외한 결과임. 성별 보정 표본 N=136과 다름.
- 모든 비율은 CSV에 0–1 척도로 저장함. `_pp` 열만 이미 100을 곱한 퍼센트포인트 값임.
- 모든 조건 차이는 Incongruent−Congruent임. NaN을 0으로 바꾸면 안 됨.
- `03_results/tables/p2_3_ce_transitions.csv`가 참가자당 한 행인 통합용 표이며, `03_results/intermediate/trial_transition_counts.npz`가 P2.4에 사용할 시행별 계산값임.
- 팀의 GitHub 수정이나 다른 팀원에게 전송하는 작업은 이 묶음 생성 과정에 포함되지 않음.