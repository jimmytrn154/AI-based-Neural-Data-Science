"""Generate complete, paired Korean/English figure explanations and reports."""
import argparse,json,hashlib,platform,importlib.metadata
from pathlib import Path
import pandas as pd
from docx.shared import Pt
from docx_helpers import new_doc,section,table,bullet
from publication_figures import FIGURES,RUNS,RUN_LABELS

ROOT=Path(__file__).resolve().parents[1]
REPO='https://github.com/jimmytrn154/AI-based-Neural-Data-Science'
SHA='c38656534e922c6bf732809069d691c2c60efe9e'
def f(x):return f'{x:.4f}' if x>=.0001 else '<.0001'
def est(r):return f'{r.estimate:+.3f} [{r.ci_low:+.3f}, {r.ci_high:+.3f}]'
def markdown_table(headers,rows):
    return '| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)+'\n'

def notes_content(t):
    return [
    {
      'title':['Figure 1 Rest 스펙트럼 분해','Figure 1 Rest spectral parameterization'],
      'lead':[
        '149명의 연속 Rest EEG에서 알파 피크와 비주기성 배경을 분리한 결과임. 품질기준 통과자는 121명이며, 이 공변량을 이용해 기존 미세상태 결과가 유지되는지 검토함.',
        'Alpha peaks and the aperiodic background were separated in continuous Rest EEG from 149 participants. A total of 121 participants passed the spectral quality criteria. These covariates were then used to examine whether the existing microstate findings were retained.'],
      'read':[
        ['(a)는 통과 표본 Control 40명과 PD 81명의 후방 전극 PSD 중앙값과 사분위 범위임. 음영은 신뢰구간이 아님. (b)는 sub-P091의 관측 스펙트럼, 전체 적합, 비주기성 배경임.',
         '(a) shows median posterior PSDs and interquartile ranges for 40 Control and 81 PD participants who passed quality checks. The shaded areas are not confidence intervals. (b) shows the observed spectrum, full fit, and aperiodic background for sub-P091.'],
        ['(c)와 (d)의 점은 개인, 굵은 세로선은 사분위 범위, 검은 가로선은 중앙값임. 그림의 집단 비교는 나이·성별을 보정하지 않은 기술통계임.',
         'In (c) and (d), points represent individuals, thick vertical lines show interquartile ranges, and black horizontal lines show medians. Group comparisons in this figure are descriptive and are not adjusted for age or sex.']],
      'method':[
        ['P3·Pz·P4·O1·Oz·O2의 선형 PSD를 평균함. 4초 Hamming 창, 50% 중첩, 중앙값 Welch를 사용하고 FOOOF 1.1.1로 2–40 Hz를 적합함. 추가 2–20 Hz 필터는 적용하지 않음.',
         'Linear PSDs were averaged across P3, Pz, P4, O1, Oz, and O2. Median Welch estimation used 4-second Hamming windows with 50% overlap; FOOOF 1.1.1 fitted 2–40 Hz. No additional 2–20 Hz filter was applied.'],
        ['알파는 중심주파수 8–13 Hz의 가장 높은 적합 피크임. 높이는 비주기성 배경 위의 log10 값이며, 원래 대역파워와 다름. 피크 미검출 시 높이 0, 존재 0, 주파수·폭은 결측으로 기록함.',
         'Alpha is the strongest fitted peak with a center frequency of 8–13 Hz. Its height is measured in log10 units above the aperiodic background and differs from raw band power. If no peak is detected, height and presence are set to zero, while center frequency and bandwidth remain missing.']],
      'interpret':[
        ['R²≥0.90, 평균 절대오차≤0.15 log10 기준을 적용함. 28명은 R² 기준을 통과하지 못함. 이는 분석용 기준이며 임상적 정상·이상 판정이 아님. 121명 중 104명에서 알파가 검출됨.',
         'Quality criteria were R² ≥ 0.90 and mean absolute error ≤ 0.15 log10 units. Twenty-eight participants failed the R² criterion. These are operational analysis thresholds, not clinical classifications. Alpha was detected in 104 of the 121 retained participants.'],
        ['예시 참가자는 통과·알파검출 표본에서 알파 주파수·높이·R²의 중앙값에 가장 가까운 사례로 자동 선택함. 이 그림만으로 집단 간 알파 차이 또는 원인 관계를 주장할 수 없음.',
         'The example participant was selected automatically as the case closest to the medians of alpha frequency, height, and R² among retained participants with detected alpha. This figure alone does not establish a group difference in alpha or a causal relationship.']],
      'caption':[
        '후방 Rest PSD 및 스펙트럼 분해. 품질기준을 통과한 121명의 분포와 대표 사례의 적합을 제시함. 알파 피크 높이와 비주기성 지수는 후속 통계모형의 공변량임.',
        'Posterior Rest PSDs and spectral parameterization. Distributions from 121 participants meeting quality criteria and a representative spectral fit are shown. Alpha peak height and the aperiodic exponent are covariates in the subsequent statistical models.'],
      'sources':'p2_8_rest_spectral.csv; rest_spectral_models.npz; figure_audit.json',
      'headers':[['항목','값'],['Measure','Value']],
      'rows':[['입력 / 통과','149 / 121'],['통과 표본 R² 중앙값','0.9825'],['통과 표본 오차 중앙값','0.0462 log10'],['알파 검출 / 미검출','104 / 17']],
      'rows_en':[['Input / retained','149 / 121'],['Median R² in retained sample','0.9825'],['Median error in retained sample','0.0462 log10'],['Alpha detected / not detected','104 / 17']],
      'widths':[4.4,2.8]
    },
    {
      'title':['Figure 2 충돌 지표의 알파 통제','Figure 2 Spectral adjustment of conflict contrasts'],
      'lead':[
        '같은 111명에서 비교한 결과, N2 ΔC의 PD−Control 차이는 Rest 알파·비주기성 성분 통제 후에도 유의함. 나머지 5개 집단 차이는 6개 검정의 BH 보정 후 유의하지 않음.',
        'In the same 111 participants, the PD-minus-Control difference in N2 ΔC remains significant after adjustment for Rest alpha and aperiodic features. The other five group contrasts are not significant after BH correction across the six tests.'],
      'read':[
        ['ΔC·ΔE는 각 시간창에서 상태 확률의 불일치−일치 차이임. D=ΔE−ΔC는 두 조건 반응의 상대적 차이이며 미세상태 D와 다름. 가로축은 이 지표의 PD−Control 차이(%p)임.',
         'ΔC and ΔE are incongruent-minus-congruent differences in state probability within each time window. D = ΔE − ΔC contrasts the two condition responses and is distinct from microstate D. The horizontal axis shows the PD-minus-Control difference in each measure, in percentage points.'],
        ['회색은 나이·성별 보정, 청록색은 여기에 Rest 알파 피크 높이·비주기성 지수·offset을 추가한 모형임. 선은 개별 95% 신뢰구간이며 다중비교 보정 구간이 아님.',
         'Gray denotes adjustment for age and sex; teal additionally includes Rest alpha peak height, aperiodic exponent, and offset. Lines are pointwise 95% confidence intervals, not intervals corrected for multiple comparisons.']],
      'method':[
        ['주 표본은 Control 39명, PD 72명임. N2 200–350 ms, theta 400–750 ms의 기존 conflict.csv를 그대로 사용함. OLS와 HC3 표준오차를 적용하고 6개 집단 검정에 BH 보정을 시행함.',
         'The primary sample comprises 39 Control and 72 PD participants. Existing conflict.csv measures use the N2 window of 200–350 ms and theta window of 400–750 ms. Models use OLS with HC3 standard errors and BH correction across the six group contrasts.']],
      'interpret':[
        ['원래 136명에서 유의했던 N2 D와 theta ΔE는 111명으로 제한한 통제 전부터 q=.0666과 .0852였음. 따라서 이후 비유의 결과를 알파 통제 때문에 차이가 사라졌다고 해석하면 안 됨.',
         'N2 D and theta ΔE were significant in the original 136 participants, but their q-values were already .0666 and .0852 in the restricted sample of 111 before spectral adjustment. Their subsequent nonsignificance therefore cannot be attributed to disappearance of the effects after alpha control.'],
        ['N2 ΔC의 양수는 PD에서 C의 불일치−일치 반응이 Control보다 더 양의 방향이라는 뜻임. 모든 PD 참가자의 C가 증가했다는 의미는 아님. 별도 3개 상호작용 검정에서 C의 시간창×집단 효과도 유지됨(q=.0031).',
         'A positive N2 ΔC group coefficient means that the incongruent-minus-congruent response of C is more positive in PD than in Control. It does not mean that C increased in every PD participant. The C window-by-group interaction also remains significant in the separate three-test family (q = .0031).']],
      'caption':[
        '동일 표본에서 Rest 스펙트럼 통제 전후의 충돌 지표 집단 차이. 점과 선은 OLS 추정치와 HC3 기반 개별 95% 신뢰구간임. N=111이며, N2 ΔC만 6개 검정 BH 보정 후 유의함.',
        'Conflict group contrasts before and after Rest spectral adjustment in a matched sample. Points and lines indicate OLS estimates and pointwise 95% confidence intervals based on HC3 standard errors. N = 111; only N2 ΔC is significant after BH correction across six contrasts.'],
      'sources':'p2_8_alpha_control_tests.csv; p2_8_model_comparison.csv; conflict.csv',
      'headers':[['지표','통제 후 추정치 [95% CI] %p','BH q'],['Contrast','Adjusted estimate [95% CI], pp','BH q']],
      'widths':[1.5,4.6,1.1]
    },
    {
      'title':['Figure 3 Rest와 과제의 C E 점유율','Figure 3 C and E coverage at Rest and during the task'],
      'lead':[
        '통제 후 Rest의 E 점유율은 PD에서 더 낮게 추정됨. Rest→Simon의 C 감소와 E 증가도 원래 미세상태 자료에서는 관찰되지만, 평균 변화량이 통제 전후 같다는 사실만으로 알파와의 독립성을 주장할 수 없음.',
        'After spectral adjustment, E coverage at Rest is estimated to be lower in PD. A decrease in C and increase in E from Rest to Simon are also observed with the original microstate data. However, unchanged mean differences after adjustment do not by themselves establish independence from alpha.'],
      'read':[
        ['(a)는 동일한 114명의 Simon−Rest 점유율 변화임. (b)는 동일한 113명의 Rest에서 PD−Control 차이임. 점은 추정치, 선은 개별 95% 신뢰구간이며, 두 패널의 비교 대상이 서로 다름.',
         '(a) shows Simon-minus-Rest coverage changes in the same 114 participants. (b) shows the PD-minus-Control difference at Rest in the same 113 participants. Points are estimates and lines are pointwise 95% confidence intervals. The panels address different comparisons.'],
        ['회색은 스펙트럼 통제 전, 청록색은 알파 높이·비주기성 지수·offset 통제 후임. (b)의 기본 모형은 나이·성별도 보정함. 유의성은 각 20개 지표·상태 검정군의 BH q로 판정함.',
         'Gray represents models before spectral adjustment and teal represents models including alpha height, aperiodic exponent, and offset. The baseline model in (b) also adjusts for age and sex. Significance is assessed using BH q-values within each family of 20 metric-by-state tests.']],
      'method':[
        ['(a)는 개인별 변화량에 대한 OLS와 HC3 표준오차임. 공변량을 표본 평균 중심으로 두므로 절편은 통제 전후 모두 관측 평균과 일치함. (b)는 참가자별 임의절편 혼합모형이며 스펙트럼×과제 항도 포함함.',
         '(a) uses OLS with HC3 standard errors for individual change scores. Because covariates are centered at their sample means, the intercept equals the observed mean both before and after adjustment. (b) uses a participant random-intercept mixed model and includes spectral-feature-by-task interactions.']],
      'interpret':[
        ['Rest E의 PD−Control 차이는 −3.345→−3.932%p, q=.0770→.0081임. 기존 원래 표본의 유의 결과가 유지되는 방향이나, 표본을 제한한 기본 모형에서는 q>.05였음을 구분해야 함.',
         'The PD-minus-Control difference in Rest E changes from −3.345 to −3.932 pp, with q moving from .0770 to .0081. This is consistent in direction with the significant finding in the original full sample, but the baseline model restricted to the current sample had q > .05.'],
        ['추가 P2.7 결합 분석에서는 눈깜박임 처리된 Rest 미세상태를 사용함. E 증가 +1.950%p(q=.0059)는 확인되지만 C 감소 −2.991%p(q=.0657)는 보정 후 유의하지 않음. 스펙트럼 자체의 눈깜박임 마스킹 재계산은 수행하지 않음.',
         'An additional joint P2.7 analysis uses blink-cleaned Rest microstate measures. The E increase of +1.950 pp remains significant (q = .0059), whereas the C decrease of −2.991 pp is not significant after correction (q = .0657). The spectra themselves were not recomputed with the P2.7 blink masks.']],
      'caption':[
        'Rest–Simon 점유율 변화와 Rest의 집단 차이. 스펙트럼 통제 전후를 동일 참가자에서 비교함. 중심화된 변화량 모형의 평균 일치는 수학적 성질이며, 알파의 인과적 영향 부재를 입증하지 않음.',
        'Rest-to-Simon coverage changes and group differences at Rest. Models before and after spectral adjustment use matched participants. Equality of means in the centered change-score models is a mathematical property and does not demonstrate absence of a causal alpha effect.'],
      'sources':'p2_8_alpha_control_tests.csv; p2_8_blink_joint_tests.csv; microstates_task.csv',
      'headers':[['비교','통제 후 추정치 [95% CI] %p','BH q'],['Comparison','Adjusted estimate [95% CI], pp','BH q']],
      'widths':[1.7,4.4,1.1]
    },
    {
      'title':['Figure 4 분석 선택에 따른 민감도','Figure 4 Sensitivity to analysis choices'],
      'lead':[
        'N2 ΔC는 주 분석과 여러 대안에서 유의하지만 모든 설정에서 유의한 것은 아님. theta ΔE는 분석 선택에 더 민감함. 특정 설정 하나만 골라 강건한 결과라고 보고해서는 안 됨.',
        'N2 ΔC is significant in the primary analysis and several alternatives, but not in every specification. Theta ΔE is more sensitive to analysis choices. Selecting only one specification would not justify a general claim of robustness.'],
      'read':[
        ['각 행은 스펙트럼 계산 또는 포함 기준을 바꾼 분석이며, 행 끝 숫자는 참가자 수임. 점과 선은 통제 후 PD−Control 차이와 개별 95% 신뢰구간임. 채운 점은 BH q<.05, 빈 점은 q≥.05임.',
         'Each row changes spectral estimation or inclusion criteria; the number at the end of the row label is the participant count. Points and lines show adjusted PD-minus-Control differences and pointwise 95% confidence intervals. Filled points indicate BH q < .05 and open points indicate q ≥ .05.'],
        ['왼쪽은 N2 ΔC, 오른쪽은 theta ΔE임. 왼쪽의 청록색과 오른쪽의 코랄색은 서로 다른 결과변수를 구분함. 각 설정 내부에서는 통제 전후 같은 사람을 사용하지만 설정 간 표본은 다름.',
         'The left panel shows N2 ΔC and the right panel shows theta ΔE. Teal on the left and coral on the right distinguish the two outcomes. Baseline and adjusted models use the same people within each specification, but samples differ between specifications.']],
      'method':[
        ['Pz는 단일 전극, Global은 64채널 평균임. Posterior mean은 중앙값 대신 평균 Welch임. All finite fits는 R²·오차 기준을 완화함. Alpha detected + CF는 알파검출 표본에서 중심주파수까지 보정함.',
         'Pz uses one electrode and Global averages all 64 channels. Posterior mean replaces median Welch with mean Welch. All finite fits relaxes the R² and error thresholds. Alpha detected + CF restricts the sample to detected alpha and additionally adjusts for center frequency.'],
        ['Rest ICA removed는 원자료에서 제거된 ICA 성분이 0개인 기록을 제외함. 이는 P2.7의 Simon 기록 제외 규칙과 다르며 모든 눈깜박임이 제거됐음을 보증하지 않음. 각 설정의 6개 집단 검정에 별도로 BH 보정함.',
         'Rest ICA removed excludes records with zero ICA components removed in the source preprocessing. This differs from the P2.7 exclusion rule for Simon recordings and does not guarantee removal of all blinks. BH correction is applied separately to the six group contrasts in each specification.']],
      'interpret':[
        ['N2 ΔC는 Global(q=.0642), Rest ICA 제외(q=.0562)에서 보정 후 유의하지 않음. theta ΔE는 Pz와 All finite fits에서만 q<.05임. 전극 선택과 표본 구성의 영향이 함께 포함됨.',
         'N2 ΔC is not significant after correction for Global (q = .0642) or the Rest ICA exclusion (q = .0562). Theta ΔE reaches q < .05 only for Pz and All finite fits. These comparisons combine effects of electrode choice and sample composition.'],
        ['한 명씩 제외한 주 분석에서 N2 ΔC의 q 범위는 .0020–.0141임. N2 D와 theta ΔE는 한 명 제외에 따라 .05의 양쪽으로 움직임. 이 진단은 P2.4의 순열검정을 대체하지 않음.',
         'In leave-one-participant-out primary analyses, N2 ΔC q-values range from .0020 to .0141. N2 D and theta ΔE cross the .05 threshold depending on the omitted participant. This diagnostic does not replace the P2.4 permutation tests.']],
      'caption':[
        'Rest 스펙트럼 정의와 표본 기준에 따른 두 충돌 집단 효과의 민감도. 각 점은 알파·비주기성 통제 후 추정치이며, 개별 95% 신뢰구간과 검정군별 BH 판정을 함께 제시함.',
        'Sensitivity of two conflict group effects to Rest spectral definitions and sample criteria. Each point is an estimate after alpha and aperiodic adjustment, accompanied by a pointwise 95% confidence interval and the BH decision within its test family.'],
      'sources':'p2_8_alpha_control_tests.csv; p2_8_sample_flow.csv; p2_8_leave_one_out.csv',
      'headers':[['설정','N','N2 ΔC q','Theta ΔE q'],['Specification','N','N2 ΔC q','Theta ΔE q']],
      'widths':[3.7,.7,1.4,1.4]
    }]

def main(root):
    tab=root/'03_results/tables';t=pd.read_csv(tab/'p2_8_alpha_control_tests.csv');notes=notes_content(t)
    primary=t[(t.run=='primary')&(t.model=='full')]
    b=primary[primary.family=='B8_group_6'];notes[1]['rows']=[[('N2' if r.window=='n2' else 'Theta')+' '+r.feature.replace('delta_','Δ').replace('D_E_minus_C','D'),est(r),f(r.q_bh)] for _,r in b.iterrows()]
    rows=[]
    for fam,label in [('RQ1_paired_OLS_20','Simon−Rest'),('RQ1_mixed_Rest_group_20','Rest group')]:
        for state in ['C','E']:
            r=primary[(primary.family==fam)&(primary.feature=='cov_'+state)].iloc[0];rows.append([label+' '+state,est(r),f(r.q_bh)])
    notes[2]['rows']=rows
    rows=[]
    for run,label in zip(RUNS,RUN_LABELS):
        a=t[(t.run==run)&(t.family=='B8_group_6')&(t.model=='full')];c=a[(a.window=='n2')&(a.feature=='delta_C')].iloc[0];e=a[(a.window=='theta')&(a.feature=='delta_E')].iloc[0]
        rows.append([label,int(c['n']),f(c.q_bh),f(e.q_bh)])
    notes[3]['rows']=rows
    for i,n in enumerate(notes):
        d=new_doc(n['title'][0])
        if i==3:
            for sty in ['Normal','List Bullet']:
                d.styles[sty].paragraph_format.space_after=Pt(3)
                d.styles[sty].paragraph_format.line_spacing=Pt(13.5)
            d.styles['Heading 1'].paragraph_format.space_before=Pt(6)
        d.paragraphs[1].text='김선우  |  P2.8  |  2026년 11월 18일'
        for lang in range(2):
            if lang:
                d.add_page_break();d.add_paragraph(n['title'][1],style='Title');d.add_paragraph('Seonwoo Kim  |  P2.8  |  18 November 2026')
            bullet(d,n['lead'][lang])
            section(d,['그림 읽기','Reading the figure'][lang],[p[lang] for p in n['read']])
            section(d,['계산 방법','Methods'][lang],[p[lang] for p in n['method']])
            d.add_paragraph(['주요 수치','Key results'][lang],style='Heading 1')
            table(d,n['headers'][lang],n.get('rows_en',n['rows']) if lang else n['rows'],n['widths'])
            section(d,['해석과 한계','Interpretation and limitations'][lang],[p[lang] for p in n['interpret']])
            section(d,['Figure 설명','Figure caption'][lang],[n['caption'][lang]])
            section(d,['근거 파일','Source files'][lang],[n['sources']])
        folder=root/'03_results/figures'/FIGURES[i][0]
        d.save(folder/(FIGURES[i][2]+'_Notes_KR_EN.docx'))
    (root/'02_code/figure_note_content.json').write_text(json.dumps(notes,ensure_ascii=False,indent=2))
    make_reports(root,t,notes)
    print('BILINGUAL_DOCUMENTS_PASS')

def make_reports(root,t,notes):
    docs=root/'04_docs';docs.mkdir(exist_ok=True)
    for lang,code in [(0,'KR'),(1,'EN')]:
        title=['P2.8 Rest 알파 통제 결과','P2.8 Rest alpha control results'][lang]
        parts=['# '+title,'','- '+['김선우 | 2026년 11월 18일','Seonwoo Kim | 18 November 2026'][lang],
               '- '+['GitHub 기준 버전','GitHub reference version'][lang]+': [`'+SHA[:12]+'`]('+REPO+'/commit/'+SHA+')','']
        for n in notes:
            parts.extend(['## '+n['title'][lang],'','- '+n['lead'][lang],''])
            for key in ['read','method']:parts += ['- '+p[lang] for p in n[key]]
            parts += ['',markdown_table(n['headers'][lang],n.get('rows_en',n['rows']) if lang else n['rows']),'']
            parts += ['- '+p[lang] for p in n['interpret']]
            parts += ['','- '+['근거','Sources'][lang]+': `'+n['sources']+'`','']
        parts += ['## '+['분석 범위','Analysis scope'][lang],'',
          '- '+['RQ1의 Rest–Simon 20개 지표·상태 조합, Rest 집단 차이, B8의 6개 집단 차이와 3개 시간창 상호작용을 분석함. 주 표에 모든 결과를 수록하며 그림에는 C·E와 핵심 충돌 지표를 제시함.',
                 'Analyses cover all 20 RQ1 metric-by-state combinations, group differences at Rest, six B8 group contrasts, and three window interactions. Complete results are retained in the tables; figures highlight C/E and the central conflict contrasts.'][lang],
          '- '+['P2.3 전이 결과, RQ3 행동·임상 연관성, 시간별 군집검정 전체를 다시 검정한 결과는 아님. P2.4 순열검정 및 최종 신규성 판단은 별도 과제임.',
                 'These results do not constitute a rerun of P2.3 transitions, RQ3 behavioral/clinical associations, or the full time-resolved cluster tests. P2.4 permutation testing and final novelty assessment remain separate tasks.'][lang],
          '- '+['P2.7 결합 분석은 주 결과를 본 뒤 추가한 보조 분석임. 주 분석 설정은 02_code/analysis_plan.json에 보존했으며, 외부에 사전등록한 계획은 아님.',
                 'The joint P2.7 analysis is a supplementary check added after the primary results were inspected. Primary settings are preserved in 02_code/analysis_plan.json; the plan was not externally preregistered.'][lang],
          '- '+['통제 후 유의성 유지가 알파의 인과적 영향 부재 또는 미세상태 E의 고유 기능을 입증하지 않음. 비유의 결과 역시 효과 없음이나 동등성을 입증하지 않음.',
                 'Retention of significance after adjustment does not prove absence of causal alpha effects or a unique functional role for microstate E. Nonsignificance likewise does not establish absence of an effect or equivalence.'][lang],
          '', '## '+['출처','Sources'][lang],'',
          '- [TEAM_TASKS.md]('+REPO+'/blob/'+SHA+'/docs/TEAM_TASKS.md)',
          '- [Continuous Rest EEG](https://drive.google.com/drive/folders/1AgnzLPj-BgZIj9L_fuL0pCR8DbY85KKA)',
          '- [Dataset guide](https://drive.google.com/file/d/1pfGno8F_wJTcKJp5Tp809EF2vOtvdbKR/view)',
          '- [FOOOF documentation](https://fooof-tools.github.io/fooof/)',
          '- [Donoghue et al. 2020](https://doi.org/10.1038/s41593-020-00744-x)']
        (docs/f'REPORT_{code}.md').write_text('\n'.join(parts))
    method_kr='''# 분석 방법과 재현 범위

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
'''
    method_en='''# Methods and reproducibility scope

- Input: continuous eyes-open Rest EEG from 149 participants, 64 channels at 500 Hz. The supplied 0.1 Hz high-pass filtering and average reference were retained. No additional filtering, re-referencing, or ICA was performed.
- Raw format: EEGLAB .set metadata and little-endian float32 .fdt arrays, read as MATLAB column-major channel-by-time data in µV. Three recordings were independently compared with MNE reads.
- PSD: 4-second Hamming windows every 2 seconds, constant detrending within each window, and density scaling. Code rejects windows crossing boundaries or containing nonfinite values. In the actual 149 recordings all windows were usable, and results matched SciPy Welch.
- Median PSDs use the SciPy finite-window bias correction. Frequencies from 0.5 to 45 Hz are saved at 0.25 Hz spacing. Mean PSDs for sensitivity analysis are also included.
- Recording criteria: at least 60 seconds of unique usable data and no more than six interpolated channels. All participants passed. Overlapping windows are not double-counted when calculating usable duration.
- Posterior ROI: arithmetic average of linear PSDs across P3, Pz, P4, O1, Oz, and O2. Alternatives use Pz, the 64-channel average, or mean Welch.
- Frozen FOOOF 1.1.1 settings: 2–40 Hz, fixed aperiodic mode, peak_width_limits=[1,8] Hz, max_n_peaks=6, min_peak_height=0.1 log10, and peak_threshold=2. Frequencies and linear PSDs are supplied; modeling is performed internally in log10 units.
- Aperiodic function: offset − exponent×log10(f). Offset is the extrapolated intercept at 1 Hz and depends on absolute voltage scaling and reference. Alpha is the strongest peak centered at 8–13 Hz. Peak bandwidth follows FOOOF's 2×Gaussian SD definition; it is not FWHM.
- Fit criteria: finite parameters, R²≥.90, and MAE≤.15 log10. These are operational analysis choices, not universal clinical thresholds. All 28 exclusions were due to R²; none exceeded the MAE threshold.
- Failure to detect alpha does not demonstrate physiological absence of alpha. Height and presence are recorded as zero; center frequency and bandwidth remain missing. Primary adjustment uses height, exponent, and offset. Additional adjustment for center frequency among detected peaks is a sensitivity analysis.
- Covariates are standardized to mean zero and SD one within each analysis sample. Group models include PD=1 versus Control=0, male=1 versus female=0, and age. Only F or M records enter group models; sub-P069, recorded as F|M, is excluded. Nongroup paired analyses may include that participant.
- Each before/after adjustment comparison uses identical participants. Original full-sample results are preserved separately under original_reference. P001 remains excluded from analyses where its Rest microstate measures failed QC, while spectral quality is evaluated independently.
- B8: baseline OLS outcome~PD+age+male is augmented with alpha height, exponent, and offset, using HC3 standard errors. BH correction covers six tests: two windows by three features. Interaction models include window-by-group and window-by-spectral terms, use participant-clustered standard errors, and correct three interaction tests separately.
- RQ1: four metrics (cov, meandur, occ, gev) by states A–E yield 20 combinations. Original Wilcoxon results are reproduced. Paired OLS models regress change scores on centered spectral covariates with HC3 errors. An unchanged mean is a mathematical property of the model, not evidence of successful causal control.
- Mixed models: outcome~task*group+age+sex+(1|subject), augmented with spectral covariates and task-by-spectral terms. Maximum likelihood estimation uses lbfgs, then powell, then bfgs as needed for convergence. Rest group effects, Control task effects, task-by-group interactions, and marginal task effects standardized to observed group proportions each form separate 20-test BH families. Additional Rest-only OLS HC3 models also use a 20-test family.
- Confidence intervals are pointwise 95% Wald intervals, not multiplicity-adjusted intervals. A CI can exclude zero while BH q≥.05. Primary and supplementary specifications are not pooled into a single FDR family.
- Sensitivities change electrode selection, PSD summary, fit thresholds, detected-alpha inclusion, or source Rest ICA-removal status; additional checks omit one participant at a time or use P2.7 blink-cleaned microstate outcomes. Primary settings are not replaced in response to these results. Sample changes between specifications are recorded.
- Approximately 3.09 GB of original .set/.fdt files are not duplicated in the ZIP. Instead, it contains both full-channel PSD arrays actually used for fitting, window starts, QC, original file IDs/URLs/sizes/SHA-256 hashes, and extraction code. The ZIP alone reproduces spectral fitting, statistics, figures, and documents. Reproduction starting from the raw EEG requires access to the original Google Drive files.
'''
    (docs/'METHODS_KR.md').write_text(method_kr);(docs/'METHODS_EN.md').write_text(method_en)
    for lang,code in [(0,'KR'),(1,'EN')]:
        r='''# P2.8 Rest alpha control — Seonwoo Kim

'''+[
'''- 확인 순서: `04_docs/REPORT_KR.md` → `03_results/figures` → `03_results/tables`임.
- `01_data`: 실제 사용한 149명×64채널 PSD, 기준 분석 CSV, 원자료 출처·해시임.
- `02_code`: PSD 추출, 스펙트럼 적합, 통계, 민감도, 검증, 그림·문서 생성 코드임.
- `03_results`: EEG 스펙트럼 특성, 통제 전후 통계, 표본 명단, 중간값, 검증 결과 및 그림임.
- `04_docs`: 한국어·영어 결과 보고서, 방법, 데이터 사전, 팀 전달 안내, GitHub 원문 스냅샷임.
- 각 Figure 폴더에는 PNG 1개, Edge에서 열 수 있는 독립 HTML 1개, 동일 내용을 담은 한·영 Word 1개가 있음. 그림 내부에는 그래프·제목·축·범례만 포함함.
- 원 EEG 약 3.09 GB는 중복 수록하지 않음. 실제 사용한 분석용 PSD 데이터가 포함되어 통계·그림의 재현이 가능함. 원 EEG 재추출은 출처 명세와 Drive 자료 이용이 필요함.
- 핵심: 주 분석에서 N2 ΔC 집단 차이(q=.0068), C 시간창×집단 효과(q=.0031), Rest E 집단 차이(q=.0081)가 확인됨. 일부 민감도 설정은 q≥.05이므로 모든 결과가 모든 설정에서 유지된다는 결론은 아님.
''',
'''- Start with `04_docs/REPORT_EN.md`, then `03_results/figures`, followed by `03_results/tables`.
- `01_data`: exact PSD inputs for 149 participants and 64 channels, reference analysis CSVs, and original source hashes/locations.
- `02_code`: PSD extraction, spectral fitting, statistics, sensitivity analyses, validation, and figure/document generation.
- `03_results`: EEG spectral features, before/after tests, sample membership, intermediates, validation, and figures.
- `04_docs`: full Korean and English reports, methods, data dictionary, team integration guide, and GitHub source snapshots.
- Each Figure folder contains one PNG, one standalone HTML that opens in Edge, and one Word file with equivalent Korean and English explanations. Images contain only charts, titles, axes, and legends.
- The approximately 3.09 GB of original EEG are not duplicated. Exact analysis PSDs are included to reproduce fitting, statistics, and figures. Raw EEG re-extraction requires the source manifest and Google Drive access.
- Main results: primary N2 ΔC group difference q=.0068, C window-by-group interaction q=.0031, and Rest E group difference q=.0081. Some sensitivity specifications yield q≥.05; results do not hold universally across all choices.
'''][lang]
        r+='''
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
'''
        (root/f'README_{code}.md').write_text(r)
    (docs/'TEAM_HANDOFF_EN.md').write_text('''# P2.8 team handoff

- Prepared by Seonwoo Kim on 18 November 2026 from repository commit `'''+SHA+'''`.
- Copy `03_results/tables/p2_8_rest_spectral.csv` to `results/features/p2_8_rest_spectral.csv`. This is an EEG-only table with 149 rows and explicit QC flags; filter `rest_analysis_qc_pass == True` for the primary analysis. Do not treat all 149 rows as QC-passing.
- Copy `03_results/figures/Figure_01_Rest_spectra/seonwoo_p2_8_spectral.png` to `results/figures/seonwoo_p2_8_spectral.png`.
- Retain the other three figures and their HTML/Word companions for review and presentation. PNGs are 600 dpi; HTML contains vector SVG and needs no external assets.
- Main statistical deliverable: `p2_8_alpha_control_tests.csv`. Read `run`, `family`, and `model` together; never mix q-values from different families. `primary` is the pre-specified posterior median analysis. `original_reference` is the original full sample, not a matched baseline.
- Primary conflict sample: 111 (39 Control, 72 PD). N2 ΔC: +2.705 pp, 95% CI [1.076, 4.334], q=.0068. C window interaction: −3.022 pp, q=.0031. N2 D and theta ΔE are not BH-significant in this primary sample, and were already nonsignificant in its matched baseline.
- Primary RQ1 mixed sample: 113. Rest E group coefficient: −3.932 pp, q=.0081; occurrence: −0.337 per second, q=.0054. The matched baseline q-values were .0770 and .0518 respectively. Report original, matched baseline, and adjusted estimates separately.
- Primary paired changes: N=114, C −3.738 pp (q=.0115), E +2.090 pp (q=.0016). Centering makes the mean invariant to spectral adjustment: this is not proof of independence from alpha. With P2.7 blink-cleaned microstate outcomes, E remains significant (+1.950 pp, q=.0059), while C does not (−2.991 pp, q=.0657).
- Important limitation: N2 ΔC does not meet BH q<.05 under every spectral/inclusion specification (global q=.0642; Rest ICA exclusion q=.0562). Do not call it universally robust. P2.4 permutation validation is still separate.
- This package does not rerun RQ3, P2.3 transitions, or the original time-cluster tests. Scope and equations are in METHODS_EN.md; complete outcomes, exclusions, and sensitivity results are retained.
- EEG features are separated from minimal age/sex/group metadata. No MoCA/UPDRS columns are included in the new spectral table. Original EEG source links/hashes and exact PSD inputs allow traceability.
- Nothing has been committed, pushed, or sent to other team members. Integrate the files through the team's review process; shared config.yaml is unchanged.
''')
    versions={p:importlib.metadata.version(p) for p in ['numpy','pandas','scipy','statsmodels','fooof','matplotlib','python-docx','mne']}
    versions['python']=platform.python_version();(root/'02_code/environment_versions.json').write_text(json.dumps(versions,indent=2))
    (root/'02_code/requirements.txt').write_text('\n'.join(f'{p}=={v}' for p,v in versions.items() if p not in ['python','mne'])+'\n')
    dictionary(root)

def dictionary(root):
    # Compact bilingual dictionary for every exported primary spectral field.
    rows=[
     ('subject_id','식별자','Anonymized participant identifier','식별자; 원자료 연결 키임'),
     ('rest_alpha_peak_cf_hz','Hz','Center frequency of strongest fitted 8–13 Hz peak; missing if absent','8–13 Hz 중 최고 피크 중심주파수이며 미검출 시 결측임'),
     ('rest_alpha_peak_height_log10','log10 power ratio','Height above fitted aperiodic background; zero if no alpha detected','비주기성 배경 위 피크 높이이며 미검출 시 0임'),
     ('rest_alpha_peak_bw_hz','Hz','FOOOF peak bandwidth, two Gaussian standard deviations, not FWHM','FOOOF의 2×Gaussian SD 폭이며 FWHM이 아님'),
     ('rest_alpha_present','0/1','At least one fitted peak centered in 8–13 Hz','8–13 Hz 중심 피크 검출 여부임'),
     ('rest_n_alpha_peaks','count','Number of fitted peaks centered in the alpha interval','알파 구간 중심 피크 수임'),
     ('rest_aperiodic_offset_log10','log10(µV²/Hz)','Aperiodic intercept extrapolated at 1 Hz','1 Hz로 외삽한 비주기성 절편임'),
     ('rest_aperiodic_exponent','dimensionless','Exponent of the fixed aperiodic spectrum','fixed 비주기성 스펙트럼 지수임'),
     ('rest_fit_r_squared','0–1','Squared correlation between observed and modeled log10 spectra, as returned by FOOOF','FOOOF가 반환한 관측·적합 log10 스펙트럼 간 상관계수 제곱임'),
     ('rest_fit_mae_log10','log10','Mean absolute log10 residual over 2–40 Hz','2–40 Hz log10 잔차의 평균 절댓값임'),
     ('rest_n_peaks','count','All fitted peaks across the model frequency range','전체 적합 주파수 구간의 피크 수임'),
     ('rest_fit_finite','boolean','Finite aperiodic parameters and fit statistics','비주기성 파라미터·적합 통계 유한 여부임'),
     ('rest_fit_qc_pass','boolean','Finite fit, R²≥.90 and MAE≤.15','유한 적합, R²≥.90, MAE≤.15 통과 여부임'),
     ('rest_recording_qc_pass','boolean','At least 60 unique usable seconds and at most six interpolated channels','고유 사용시간≥60초, 보간 채널≤6 통과 여부임'),
     ('rest_analysis_qc_pass','boolean','Both spectral-fit and recording QC pass','스펙트럼·원기록 QC 모두 통과 여부임')]
    pd.DataFrame(rows,columns=['column','unit','definition_EN','definition_KR']).to_csv(root/'04_docs/SPECTRAL_DATA_DICTIONARY.csv',index=False,encoding='utf-8-sig')
    text='''# Data dictionary and file map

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
'''
    (root/'04_docs/DATA_DICTIONARY.md').write_text(text)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);main(p.parse_args().root)
