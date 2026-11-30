# P2.5 | 선우 팀 인계 패키지 (2026-11-30)
**부분 완료 / 신규 분석 및 기존 결과 재현 완료, 오답 EEG 신규 back-fit 미완료.**

P2.5에서 선우의 역할은 민서의 trial-level 분석(같은 incongruent 조건의 정답/오답, RT)을 지원하는 것임. 137명 정답 43,988개 라벨과 원본 시행표 52,306행의 정합 확인. 기존 Minseo의 결과를 신규 결과로 표기하지 않음.

## 결과
- 정답 시행: congruent theta/late E와 RT의 양의 연관성만 6개 검정 BH 보정 후 유지. Incongruent에서는 유의한 RT 연관성 미확인.
- 행동 자료: 동일 QC의 incongruent 오답은 정답보다 평균 조정 RT 114.07 ms 짧음(137명, 24,427시행, 오답 3,455). EEG 차이 자체를 뜻하지 않음.
- 136명 정답 시행 후기 E 조건효과(PD−Control) −2.689%p, p=.00215(RT/pre-state 보정). 사후 시간창이므로 탐색적임.
- Rest→Simon ΔE–오류율 공통 135명 회귀 β=.0872, p=.6312; Minseo 결과 재현.
- RT 이동 proxy 6개 결과 전부 재현. 실제 response-locked EEG back-fit 아님.
- 기존 Minseo 오답 EEG: 135명, 24,213시행, β=−.896%p, p=.195. 원본 trialwise EEG 미확보로 신규 검증 아님.

## 구성
`01_data` 집계 참조자료·출처, `02_code` 분석/선택적 원시 EEG 재분석 코드, `03_results` 표·그림·검증, `04_docs` 한영 방법·보고서·인계 안내. 개인별 EEG/임상/행동 원자료를 중복 배포하지 않음. 원본은 기존 P2.3/P2.8 ZIP을 사용함.

## 실행
Python 환경에서 `python -m pip install -r 02_code/requirements.txt` 후:
```
python 02_code/run_p2_5.py --p23 /path/P2_3_Seonwoo_Team_Handoff_Updated.zip --p28 /path/P2_8_Seonwoo_Team_Handoff.zip
python 02_code/make_figures.py
```
오답 EEG 독립 검증은 로컬 Dataset_ALL 및 P2.3 historical requirements 필요. `02_code/run_error_eeg_local.py`는 원본 EEG에서 검증되지 않은 실행용 초안임. raw EEG 재분석을 실행하지 않았으므로 결과를 생성했다고 주장하지 않음. `04_docs/ERROR_EEG_NEXT.md` 참조.
