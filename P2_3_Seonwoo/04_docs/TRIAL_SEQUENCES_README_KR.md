# 보현과 Chuong에게 전달하는 P2.3 시행별 상태 순서

- **목적:** P2.4의 segment-shuffle·Markov surrogate에 필요한 실제 시행별 A–E 순서를 제공하고, 기존 P2.3 전이 결과와 연결하는 자료임.
- **핵심 파일:** `03_results/features/p2_3_trial_label_sequences.csv`임. GitHub 통합 시 대응 경로는 `results/features/p2_3_trial_label_sequences.csv`임.
- **범위:** 137명, 정답 시행 43,988개, 시행당 251개 표본, 총 11,040,988행과 머리글 1행임. −200~800 ms, 250 Hz 자료임.
- `03_results/validation/trial_sequence_validation.json`으로 검증 결과를 먼저 확인한 뒤, `02_code/trial_sequence_loader.py`로 읽으면 됨. 큰 CSV이므로 Python에서 나누어 읽는 방법을 권장함.

## 열의 의미

| 열 | 정확한 의미 |
|---|---|
| `subject_id` | 기존 익명 참가자 ID이며 137명 전체를 유지함 |
| `trial` | 원본 TSV의 **0부터 시작하는 행 위치**임. `match_trials`가 연결하는 cue epoch 행과 같음. TSV 안의 `trial` 열 값과 혼동하면 안 됨. `tsv.iloc[trial]`로 연결하며, 제외된 시행 번호는 빈 번호로 남음 |
| `sample` | **전체 resampled epoch의 0부터 시작하는 표본 번호**임. 200~450을 유지함. 잘라낸 배열 내부 번호가 필요하면 `sample - 200`을 사용함 |
| `time_ms` | 자극 제시 기준 시간임. `-1000 + 4 × sample`이며 −200, −196, …, 800 ms임. 0 ms는 sample=250임 |
| `label` | A·B·C·D·E 또는 `-1`임. 기존 NPZ의 0~4를 A~E로 바꾸며, 미분류 −1은 보존함 |
| `condition` | `congruent` 또는 `incongruent`임. 원본 `beh_congruentcondition`의 1·2에 각각 대응함 |
| `accuracy` | 원본 `beh_accuracy`임. 정답만 선택하는 규칙 때문에 이 CSV의 값은 모두 1임 |
| `rt_ms` | 원본 `beh_rt`의 밀리초 단위 반응시간임. 초 단위 `rt_eeg`와 다른 열임 |

- `(subject_id, trial, sample)`이 한 행을 고유하게 구분하는 키임. 참가자 ID·원본 시행 행·표본 번호 순으로 정렬됨. 다른 시행을 이어 붙이거나 시행 번호를 다시 매기면 안 됨.
- `p2_3_trial_index.csv`는 시행당 한 행인 색인표임. 원본 TSV의 `source_trial_value`, NPZ 내부 시행 위치, 큰 CSV에서 시작하는 행 위치를 연결함. 시작 행은 머리글을 제외하고 0부터 셈. 조건·정확도·RT·검증된 `bad_epoch=False`도 담김.
- 새 CSV 두 개에는 group·age·sex 열이 없음. ID 접두어만으로 임상정보를 대신 추정하지 말고, 필요한 분석에서 팀의 원본 메타데이터를 연결해야 함.

## 검증한 내용

1. 원본 TSV 137개의 파일 해시가 라벨 추출 당시 기록과 일치하는지 확인함. 정확도·조건·반응시간·시행 행을 원본과 대조함.
2. cue epoch HDF5 137개에서 `badEpoch`·원래 시간축·표본화율·배열 크기를 확인함. `정답 AND badEpoch 아님 AND 150≤RT≤1500`으로 다시 고른 행 목록이 기존 라벨의 행 목록과 정확히 일치하는지 확인함. 조건당 최소 40개 시행도 확인함.
3. 내보낸 CSV를 다시 읽어 라벨 11,040,988개, 시간, 시행 정보를 모두 대조함. −1도 비교 대상임.
4. CSV에서 analysis·N2·theta 전이 수와 분모를 다시 계산해 기존 20,550개 전이 행렬 셀과 비교함. N2·theta 시행별 행렬 87,976개도 비교함.
5. CSV 순서로 정확한 기대 전이 수까지 다시 계산하고 기존 N2·theta 시행별 기대 행렬과 비교함. 다시 계산한 관찰·기대 전이 수로 참가자별 지표·조건 차이를 확인함. 원래 S4 상태 확률도 CSV 라벨에서 재현함. 기존 p값을 새로운 값으로 교체하지 않음.

- 이번에 다시 읽은 EEG 파일 내용은 HDF5의 시행 제외 정보와 시간축 등 메타데이터임. 전체 EEG 신호의 파일 해시를 새로 계산하거나, 전처리·back-fitting을 다시 수행한 것은 아님. 기존 추출 당시의 원본 해시와 검증 기록은 보존됨.
- 근거는 `01_data/epoch_metadata/source_manifest.json`, `03_results/validation/trial_source_checks.csv`에 담김.

## 전처리와 경계 처리

- 보존한 원래 추출 코드는 전체 epoch를 2–20 Hz로 필터링하고, 250 Hz로 resample한 뒤, 공통 K=5 template으로 back-fit한 다음에 시간창을 자르는 순서임.
- 원본은 500 Hz에서 −1000~2498 ms이며, resample 후 전체 라벨은 −1000~2496 ms의 875개 표본임. smoothing factor=10, half-window=10표본, minimum segment length=5표본, `reject_edges=True`와 A–E 순서를 유지함.
- `reject_edges=True`는 **전체 epoch**의 첫·마지막 구간에 대한 처리임. 잘라낸 −200~800 ms의 첫·마지막 구간을 새로 −1로 바꾸면 안 됨. −1을 채우거나 삭제한 뒤 양옆 상태를 연결하면 안 됨.
- 같은 시행·같은 시간창 안에서 인접한 두 표본이 모두 유효하고 서로 다른 상태일 때만 전이로 셈. 같은 상태, 시행 경계, −1 경계, 시간창 경계를 넘는 전이는 세지 않음.
- N2는 200≤time_ms≤350으로 선택해 200~348 ms의 38개 표본을 사용함. theta는 400≤time_ms≤750으로 선택해 400~748 ms의 88개 표본을 사용함.
- 시간창을 자르면 run의 일부가 잘릴 수 있음. 주변 구간 정보가 필요할 때 사용할 전체 875표본 NPZ도 포함함. Surrogate 방법마다 구간 길이·처음과 끝·미분류 구간을 어떻게 처리하는지 정해야 함.

## 재생성 명령

```sh
python -m pip install -r 02_code/requirements.txt
python 02_code/export_trial_sequences.py --output-dir reproduced_export
python 02_code/trial_sequence_loader.py --subject sub-C001
```

- 첫 명령은 환경 설치, 둘째는 CSV 생성과 검증, 셋째는 전달 파일의 한 참가자 읽기 예시임. 검증 성공 문구는 `P2_3_TRIAL_SEQUENCE_EXPORT_AND_VALIDATION_PASS`임.
- ZIP 안의 파일만으로 CSV를 재생성할 수 있음. 통계 전체 재실행은 최상위 README의 별도 명령을 따름.
- `02_code/source_reference/extraction_context/`에는 원래 추출 코드·설정·K=5 template·참조 확률을 추가 보존함. 이 EEG 추출 자체를 다시 실행하려면 원본 EEG가 별도로 필요함.
- 큰 CSV를 시행별로 읽는 Python 예시는 영문 README에 있으며, 반환 라벨 코드는 A=0, …, E=4, 미분류=−1임.

## 팀원의 다음 작업

| 담당 | 이 ZIP에서 사용할 자료 | 다음 작업 |
|---|---|---|
| 보현 | 시행별 CSV, 시행 색인표, 기존 P2.3 요약·상세 전이표·시행별 행렬 | P2.4 transition surrogate 진행 및 기준 결과와 비교함. 고정 표본·surrogate 정의·다중비교 검정군을 명시함 |
| Chuong | 시행별 CSV, `p2_3_ce_transitions.csv`, 생성 코드·검증 JSON·README | GitHub 결과 경로에 대응시켜 통합 검토함. 큰 원본 CSV의 저장 방식은 실제 게시 전에 정해야 함 |

- 전달 라벨은 sub-P069를 포함한 N=137임. 집단·나이·성별 분석은 팀의 `subjects.csv`를 로컬에서 연결함. Simon 집단 분석의 sex-complete N=136과 P2.3 보조 검정의 분모가 모두 정의된 N=134는 제외 이유가 서로 다름.
- P2.5의 정답 대 오답 분석은 별도 업무임. 원본 시행표에는 다른 행동 반응 행도 있지만, 오답 시행의 EEG 라벨은 이 ZIP에 없음. 별도 추출 규칙을 정해야 함.
- P2.3에서 제공할 전이 surrogate·통합용 자료를 포함한 ZIP임. P2-B7·P2-B8 코드, `conflict.csv`, 임상 공변량은 팀이 이미 사용하는 별도 입력이며, 그 전체 업무를 이 ZIP에서 다시 수행한 것은 아님.
- GitHub와 원본 Drive 공유 권한은 변경하지 않음.

## 근거

- [TEAM_TASKS 74060f9](https://github.com/jimmytrn154/AI-based-Neural-Data-Science/blob/74060f948c602ea68cdab2ed488f7fc97823b43f/docs/TEAM_TASKS.md)
- [팀 update](https://drive.google.com/file/d/1tCTys8NWiuDQ7gUdGXEADUXgO_2ZATgn/view)
- [원본 시행표](https://drive.google.com/drive/folders/16wepH25YgcoROlRwkzjmvXaOUYoBi2iY)
- [원본 epoch](https://drive.google.com/drive/folders/1sxemGLXjfIrltZJ6zm5wmKrwubuWSa2s)
- 요청 당시 GitHub 자료는 `04_docs/source_snapshots/update_2026-11-18/`에 보존함.
