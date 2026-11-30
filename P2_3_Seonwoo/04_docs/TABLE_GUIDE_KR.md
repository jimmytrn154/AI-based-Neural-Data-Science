# 결과 파일·변수 안내

## 파일별 목적

| 파일 | 한 행의 단위 | 목적 |
|---|---|---|
| `p2_3_primary_tests.csv` | 시간창×C↔E 방향, 총 4행 | 출현량을 고려한 주 검정의 효과·CI·보정 p를 확인함 |
| `p2_3_secondary_tests.csv` | 시간창×보조 지표, 총 14행 | 조건부 전이 확률·비대칭·E 출처 차이를 확인함 |
| `p2_3_ce_transitions.csv` | 참가자, 총 137행 | 조건별 지표와 불일치−일치 차이를 다른 팀 분석에 연결함 |
| `p2_3_transition_details.csv` | 참가자×조건×시간창×출발×도착, 총 13,700행 | 실제·기대 전이 수, 분모, 확률, 전체 전이 대비 비중을 확인함 |
| `p2_3_E_origins.csv` | 참가자×조건×시간창×E 출처, 총 3,288행 | E 직전 상태와 이전 상태를 알 수 없는 구간을 구분함 |
| `p2_3_subject_qc.csv` | 참가자×조건×시간창, 총 548행 | 시행 수·유효 표본·전이 분모·경계 구간을 확인함 |
| `p2_3_equal_trial_sensitivity.csv` | 주 검정, 총 4행 | 조건별 시행 수를 맞춰도 결론이 유지되는지 확인함 |
| `p2_3_equal_trial_subject_features.csv` | 참가자, 총 137행 | 200회 균형 표본의 평균 주 지표 차이를 제공함 |
| `p2_3_global18_sensitivity.csv` | 주·보조 검정, 총 18행 | 공통 134명·18개 동시 보정 결과를 확인함 |
| `validation/exact_null_patterns.csv` | 서로 다른 A–E run 개수 조합 | 가능한 순서 수와 정확한 기대 전이 수를 점검함 |
| `intermediate/trial_transition_counts.npz` | 시행×시간창의 배열 | P2.4에서 참가자 요약 이전의 전이 수를 재사용함 |

## 주 지표와 보조 지표

| `metric` 값 | 뜻 |
|---|---|
| `excess_share_C_to_E`, `excess_share_E_to_C` | `(관찰−기대 전이 수)/전체 비자기 전이 수`임. 기대값을 초과한 해당 방향의 비중임. |
| `prob_C_to_E`, `prob_E_to_C` | 출발 상태에서 다른 상태로 나간 전이 중 해당 도착 상태로 간 비율임. |
| `net_C_to_E_share` | `(C→E 수−E→C 수)/전체 비자기 전이 수`임. 방향 비대칭의 공통 분모 지표임. |
| `origin_A/B/C/D_to_E` | 이전 상태가 확인된 E 진입 중 각 상태에서 들어온 비율임. |

- 모든 원 비율은 0–1 단위임. `excess_share`·차이값은 음수일 수 있음.
- `_pp` 열은 이미 100을 곱한 퍼센트포인트임. 다시 100을 곱하면 안 됨.
- `p2_3_ce_transitions.csv` 열 이름은 `simon_<window>_<con/inc/delta>_<metric>`임.
- `con`은 일치, `inc`는 불일치, `delta`는 불일치−일치임. 참가자 ID를 기준으로 다른 데이터와 결합해야 함.

## 통계 결과 열

| 열 | 뜻·이유 |
|---|---|
| `family` | 함께 다중비교 보정한 검정군임. 검정군이 다르면 보정 p를 같은 조건의 값으로 비교하면 안 됨. |
| `window`, `metric` | 어떤 시간창의 어떤 지표를 검정했는지 표시함. |
| `n` | 실제 검정에 포함된 공통 표본 수임. |
| `n_available_individually` | 해당 지표만 따로 보면 계산 가능한 사람 수임. 실제 공통 검정군 N과 다를 수 있음. |
| `mean_congruent`, `mean_incongruent` | 해당 검정군의 동일한 참가자에서 계산한 조건별 평균임. 원 비율 단위임. |
| `mean_difference` | 참가자별 불일치−일치 차이의 평균임. 원 비율 단위임. |
| `mean_difference_pp` | 위 평균 차이에 100을 곱한 %p 값임. |
| `ci95_low_pp`, `ci95_high_pp` | 참가자 bootstrap으로 구한 개별 95% CI임. 다중비교 보정 구간은 아님. |
| `cohen_dz` | 참가자별 차이의 평균/표준편차임. 단위 없는 대응표본 효과크기임. |
| `t` | 참가자 평균 차이를 그 표준오차로 나눈 통계량임. |
| `p_signflip` | 해당 검정만의 양측 부호반전 p값임. |
| `p_fwer_maxT` | 같은 검정군의 최대 절댓값 t를 이용한 FWER 보정 p값임. 주요 판단 기준임. |
| `family_tests`, `n_permutations` | 함께 보정한 검정 수와 부호반전 반복 수임. |
| `significant_fwer_05` | 해당 보정 p가 .05보다 작은지 나타내는 값임. |

## 상세 전이 표 열

| 열 | 뜻·이유 |
|---|---|
| `subject_id`, `condition`, `window` | 참가자·조건·시간창을 식별함. |
| `from_state`, `to_state` | 출발·도착 상태임. 자기 전이의 수는 0임. |
| `n_trials` | 이 조건에 포함된 정답 시행 수임. |
| `observed_count` | 실제 전이 수임. 단순 횟수를 조건 효과로 해석하면 시행 수의 영향을 받을 수 있음. |
| `exact_expected_count` | 각 시행의 유효 구간별 run 개수를 유지한 모형의 기대 전이 수임. |
| `n_outgoing_from_state` | 해당 출발 상태에서 나간 모든 관찰 전이 수임. 조건부 확률의 분모임. |
| `expected_outgoing_count` | 해당 출발 상태에서 나가는 기대 전이 수의 합임. |
| `total_transitions` | 해당 참가자·조건·시간창의 모든 비자기 전이 수임. 주 지표의 분모임. |
| `observed_probability` | 실제 전이 수/실제 출발 분모임. 기존 transition_probability와 같은 정의임. |
| `expected_probability_ratio_of_counts` | 기대 전이 수/기대 출발 분모임. 무작위 비율 자체의 기대값과 같다고 가정하지 않음. |
| `observed_share`, `expected_share` | 각각 실제·기대 전이 수를 전체 전이 수로 나눈 값임. |
| `excess_share` | observed_share−expected_share임. |

## E 출처·QC 열

- `origin`: A/B/C/D는 관찰된 직전 상태임. `window_start`는 시간창 시작부터 E인 구간임. `after_unlabeled`는 미분류 직후의 E 구간임.
- `n_E_runs`: 시간창 안에서 관찰된 모든 E 구간 수임. `count`는 해당 출처의 구간 수임.
- `n_known_entries_to_E`: A–D에서 E로 들어오는 것이 시간창 안에서 직접 관찰된 진입 수임.
- `share_of_all_E_runs`: 해당 출처 구간 수/전체 E 구간 수임.
- `share_of_known_entries_to_E`: A–D 출처의 구간 수/직전 상태를 아는 진입 수임. 경계·미분류 출처에는 정의하지 않음.
- QC의 `requested_start/end_ms`는 요청 시간창이며 `actual_start/end_ms`는 실제 포함된 표본 시점임.
- `samples_per_trial`, `n_valid_samples`, `n_unlabeled_samples`는 표본 수 확인값임.
- `outgoing_C`, `outgoing_E`, `known_entries_to_E`는 확률의 분모가 0인지 판단하는 값임.
- `window_initial_E_runs`, `E_after_unlabeled_runs`는 출처를 단정할 수 없는 E 구간을 추적함.
- `balanced_trials_per_condition`은 두 조건 중 시행 수가 적은 쪽의 수이며, 균형 민감도 분석에서 각 조건에 사용한 시행 수임.

## 시행별 NPZ 결과

- `subject_ids`, `window_names`, `state_names`는 배열의 인덱스 사전임.
- `subject_index`, `trial_row_zero_based`, `condition`, `window_index`는 각 행을 원래 참가자·시행·조건·시간창에 연결함.
- `observed`와 `expected`의 모양은 각각 `(87976, 5, 5)`임. 첫 번째 상태 축은 from, 두 번째 상태 축은 to임.
- `signflip_maxT_nulls.npz`는 네 검정군의 50,000개 최대 절댓값 t 값임. 시행별 전이 surrogate 배열과 혼동하면 안 됨.

## 해석 시 유지할 조건

- 분모가 0인 NaN은 관찰된 확률 0과 다름.
- 원 표본의 점유 확률·duration·GEV와 이번 전이 지표는 서로 다른 변수임.
- 보조 N=134와 집단 보정 분석의 N=136은 서로 다른 기준에서 나온 표본 수임.
- 유의하지 않음은 효과 없음의 증명이 아님. 주 결과는 이번 모형·시간창·검정군에 조건부인 판단임.


## 시행별 순서 전달을 위한 추가 파일

- `03_results/features/p2_3_trial_label_sequences.csv`: 한 행이 한 시행의 한 시점임. 8개 열로 참가자·원본 시행·표본·시간·상태·조건·정확도·반응시간을 보존함.
- `03_results/features/p2_3_trial_index.csv`: 한 행이 한 시행임. 원본 TSV·NPZ·CSV 위치를 연결하는 색인표임.
- `03_results/validation/trial_source_checks.csv`: 한 행이 한 참가자임. 원본 파일 해시, 정답·badEpoch·RT 선택 기준, 시행 수 검증 결과임.
- `03_results/validation/csv_transition_agreement.csv`: 참가자·조건·시간창별 관찰 전이 행렬 재계산과 기존 결과의 일치 여부임.
- 열별 정확한 뜻과 0기반 번호 규칙은 `TRIAL_SEQUENCES_README_KR.md`를 참고해야 함.
