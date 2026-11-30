# 분석 방법과 재현 범위

- 입력: 149명의 눈뜬 Rest 연속 EEG 64채널, 500 Hz임. 제공 자료의 0.1 Hz 고역통과·평균참조 상태를 유지하고 추가 필터·재참조·ICA를 수행하지 않음.
- 원자료 구조: EEGLAB .set 메타데이터와 .fdt little-endian float32 배열임. 배열은 MATLAB column-major channel×time으로 읽고 단위는 µV임. 3개 기록에서 MNE 읽기와 독립 비교함.
- PSD: 4초 Hamming 창, 2초 간격, 창별 상수 detrending, density scaling임. boundary를 가로지르거나 비유한 값이 있는 창을 제외하도록 구현함. 실제 149개 기록은 모든 창을 사용할 수 있었으며 SciPy Welch와 일치함.
- 중앙값 PSD는 유한 창 수에 대한 SciPy 편향 보정을 적용함. 0.5–45 Hz를 0.25 Hz 간격으로 저장함. 보조 분석용 평균 PSD도 포함함.
- 원기록 기준: 고유 사용시간 60초 이상, 보간 채널 수 6개 이하임. 전원 통과함. 창 중첩을 중복 계산한 시간이 아님.
- 후방 ROI: P3, Pz, P4, O1, Oz, O2의 선형 PSD를 산술평균함. 보조 분석은 Pz, 64채널 평균, 평균 Welch임.
- FOOOF 1.1.1 고정 버전: 2–40 Hz, fixed aperiodic, peak_width_limits=[1,8] Hz, max_n_peaks=6, min_peak_height=0.1 log10, peak_threshold=2임. 주파수·원래 선형 PSD를 입력하고 내부적으로 log10 모델링함.
- 비주기성 함수: offset − exponent×log10(f)임. offset은 1 Hz의 외삽 절편이며 절대 전압·참조 방식의 영향을 받음. 알파는 8–13 Hz 중심주파수를 가진 최고 피크이며, 피크 폭은 FOOOF의 2×Gaussian SD 정의임. FWHM이 아님.
- 적합도 기준: 유한 파라미터, R²≥.90, MAE≤.15 log10임. 이 기준은 보편적 임상 컷오프가 아닌 분석 선택임. 품질 탈락 28명 모두 R² 기준에 의한 탈락이며 MAE 초과자는 없음.
- 알파 미검출은 알파가 생리학적으로 없다는 뜻이 아님. 높이 0과 presence=0으로 기록하고 주파수·폭은 결측으로 유지함. 주 통제에는 높이, exponent, offset을 사용함. 검출자에서 중심주파수를 추가한 분석은 보조 분석임.
- 공변량은 분석별 표본에서 평균 0, 표준편차 1로 표준화함. 집단 모형은 PD=1, Control=0, male=1, female=0 및 나이를 포함함. 성별 F 또는 M만 포함하며 sub-P069의 F|M은 집단 분석에서 제외함. 비집단 paired 분석에는 포함 가능함.
- 매 비교에서 통제 전후 같은 참가자를 사용함. 원래 전체표본 결과는 original_reference로 별도 보관함. Rest 미세상태 QC로 제외된 P001은 해당 미세상태 분석에서 계속 제외하지만, 스펙트럼 자체의 통과 여부는 별도로 평가함.
- B8: OLS outcome~PD+age+male 기본 모형에 알파 높이·지수·offset을 추가하고 HC3 표준오차를 사용함. 2개 시간창×3개 지표의 6개 검정에 BH 보정함. 상호작용 모형은 시간창×집단 및 시간창×스펙트럼 항, 참가자 cluster 표준오차를 사용하며 3개 검정을 별도 보정함.
- RQ1: 4개 지표(cov, meandur, occ, gev)×A–E=20개 조합임. 원래 Wilcoxon 결과를 재현함. paired OLS는 변화량~중심화된 스펙트럼, HC3임. 평균이 그대로인 것은 모형의 수학적 성질이며 인과적 통제의 성공 판정이 아님.
- 혼합모형: outcome~task*group+age+sex+(1|subject)에 스펙트럼과 task×스펙트럼을 추가함. 최대우도 ML, lbfgs→powell→bfgs 순으로 수렴을 확인함. Rest 집단, Control의 task 효과, task×group, 관측 집단비율로 표준화한 전체 task 효과를 각 20개 검정군으로 별도 BH 보정함. 추가 Rest-only OLS HC3도 20개 검정군으로 제시함.
- 신뢰구간은 Wald 개별 95% 구간임. 다중비교 보정 구간이 아니므로 CI가 0을 제외하더라도 BH q≥.05일 수 있음. 주 모형과 보조 모형 전체를 하나의 FDR 검정군으로 묶은 것은 아님.
- 보조 분석: 전극/PSD 요약/적합도 기준/알파검출/원 Rest ICA 제거 여부 변경, 참가자 한 명씩 제외, P2.7 blink-cleaned 미세상태와의 결합임. 결과에 맞춰 주 설정을 대체하지 않음. 분석 선택에 따른 표본 변화도 함께 기록함.
- 원본 약 3.09 GB의 .set/.fdt는 ZIP에 중복 수록하지 않음. 대신 실제 적합에 사용한 전 채널 PSD 두 종류, 창 시작점, QC, 원본 ID·URL·크기·SHA-256 및 원자료 재추출 코드를 제공함. ZIP만으로 스펙트럼 적합부터 통계·그림·문서까지 재현 가능함. 원 EEG부터의 재현에는 원 Google Drive 접근이 필요함.
