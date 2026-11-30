# Data dictionary and file map

## Participant and model tables

- `subject_id` connects all participant-level tables. `group` is Control or PD, `age` is years, and `gender` retains original F/M/F|M text. `has_rest`, `has_simon`, and `trials_simon` preserve source availability/QC flags. Group models require F or M.
- `p2_8_rest_spectral.csv`: one EEG-only row per participant, primary posterior median definition. Every field is defined in SPECTRAL_DATA_DICTIONARY.csv.
- `p2_8_spectral_fits_long.csv`: one row per participant and region (596 total). Feature names omit the `rest_` prefix. `region` is posterior_median, Pz_median, global_median, or posterior_mean.
- `p2_8_alpha_control_tests.csv`: one row per run/family/model/window/feature/term. `estimate`, `se`, `ci_low`, `ci_high`, `p_value`, `q_bh`, `reject_bh` are the effect, standard error, pointwise 95% limits, raw p, family BH q, and q<.05 flag. `n` is participants, not long-format observations; `n_PD` is PD participants when applicable. `unit` is pp, ms, or s^-1.
- `run`: primary, Pz, global, mean_Welch, all_finite, alpha_detected_CF, Rest_ICA_removed, or original_reference. `model`: baseline, alpha_only, aperiodic_only, full. Baseline group models already contain age/sex; paired OLS baseline is intercept-only. Full adds all three spectral terms, plus center frequency only in alpha_detected_CF.
- `family`: B8_group_6, B8_interaction_3, Rest_group_20, RQ1_paired_OLS_20, RQ1_Wilcoxon_20, or an RQ1_mixed_*_20 family. BH is applied within each run × family × model. No global correction pools all specifications.
- `window`: n2=200–350 ms, theta=400–750 ms; inherited 250 Hz grid samples end at 348 and 748 ms. `theta_minus_n2` is a between-window contrast, not an oscillation-power measurement.
- `feature`: delta_C/delta_E are incongruent−congruent state probabilities, converted to pp in the tests. D_E_minus_C is ΔE−ΔC and is not microstate D. RQ1 metric_state names combine cov (coverage, pp), meandur (mean duration, ms), occ (occurrences/s), gev (global explained variance, pp) with A–E.
- `term`: PD_minus_Control or PD is the group coefficient; task is the Control Simon−Rest coefficient; PD_x_task or PD_x_theta is an interaction. marginal_task_change is standardized over observed group proportions; mean_at_sample_mean_spectra is the centered paired OLS intercept. The original Wilcoxon rows have no regression term; their estimate is the descriptive mean, not the signed-rank statistic.
- `p2_8_model_comparison.csv`: baseline/full columns joined for the same run and hypothesis. `same_sample_n`, `same_sign`, `same_significance_side`, and `holds` are diagnostic flags. `holds` means same sign and same q<.05 status, not proof of equivalence or robustness. `estimate_change` = adjusted−baseline.
- `p2_8_sample_flow.csv` and `p2_8_sample_membership.csv`: counts and exact included IDs by analysis sample and run. Primary spectral/Rest-group/paired/paired-group/conflict samples differ because their source availability and demographic requirements differ.
- `p2_8_exclusion_ledger.csv`: all 149 participants with source/QC and inclusion flags. False inclusion is not necessarily poor EEG: it may reflect missing Simon data, Rest microstate exclusion, or ambiguous sex.
- `p2_8_covariate_vif.csv`: variance inflation factors of the primary conflict design. Values describe collinearity, not statistical significance.
- `p2_8_mixed_model_diagnostics.csv`: convergence, optimizer, likelihood, random intercept variance and optimizer warnings. A warning from a rejected initial optimizer may be retained even if a later optimizer converged.
- `p2_8_leave_one_out.csv`: full-model B8 results after omitting the named participant, with BH applied separately in each omission and test family.
- `p2_8_blink_joint_tests.csv`: post-primary supplementary analysis replacing only Rest microstate outcomes with P2.7 blink-cleaned values. Spectral covariates are unchanged. Its membership and convergence tables are separate.

## Exact numerical arrays

- `rest_channel_psd.npz`: subject_ids (149), channel_names (64), frequencies_hz (179, 0.5–45 in 0.25-Hz steps), psd_median_uv2_per_hz and psd_mean_uv2_per_hz (149×64×179). All power arrays are linear µV²/Hz. Load with numpy.load(..., allow_pickle=False).
- `rest_spectral_models.npz`: observed_psd_uv2_per_hz, modeled_log10_psd, aperiodic_log10_psd (4 regions×149 participants×153 frequencies, 2–40 Hz). subject_ids, regions, frequencies_hz specify axes.
- `all_spectral_peaks.json`: every fitted peak as [center frequency, height above aperiodic, bandwidth] and Gaussian parameters [center, Gaussian height, SD]. These heights can differ when peaks overlap.
- `welch_segment_starts.json`: zero-based sample start indices of retained 4-second windows for every participant. Divide by 500 to obtain seconds.
- `rest_recording_qc.csv`: sampling, sample/channel counts, total/unique usable duration, segment/boundary counts, original interpolated/ICA-removed component counts, source filenames/hashes, QC, and SciPy cross-check status.
- `primary_conflict_model_input.csv`: exact joined primary regression inputs. The conflict fields remain in source proportions here; output test coefficients are multiplied by 100 to report pp.

## 한국어 요약

- 참가자 연결 키는 subject_id임. 스펙트럼 주 특성표는 149행이며 rest_analysis_qc_pass가 참인 121명만 주 스펙트럼 통과자임. 각 변수의 한국어 정의는 SPECTRAL_DATA_DICTIONARY.csv에 수록함.
- 통계표는 run×family×model을 함께 읽어야 함. estimate는 추정치, se는 표준오차, ci_low/ci_high는 개별 95% 신뢰구간, p_value는 원 p, q_bh는 해당 검정군 BH q임. n은 참가자 수임.
- 같은 표 안에서도 주 분석, 원래 전체표본, 보조 설정은 서로 다른 비교임. model_comparison의 holds는 방향과 q<.05 여부가 같다는 기계적 표시일 뿐 동등성 입증이 아님.
- membership은 정확한 분석별 참가자 명단, exclusion_ledger는 제외 원인 확인용임. 성별 모호함·과제자료 부재·기존 미세상태 QC와 스펙트럼 QC를 구분해야 함.
- PSD는 선형 µV²/Hz이며 NPZ의 subject_ids·channel_names·frequencies_hz가 각 축의 순서를 정의함. 스펙트럼 적합 파일의 modeled/aperiodic 배열만 log10임.
- delta_C·delta_E는 불일치−일치 확률차, D_E_minus_C는 ΔE−ΔC임. D_E_minus_C를 미세상태 D로 해석하지 않아야 함. 시간창 theta는 이 표에서 400–750 ms 분석 구간의 이름임.
