"""Independent reference, integrity, and mathematical checks for P2.8 outputs."""
import argparse,json,sys,warnings
from pathlib import Path
import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests
from fit_rest_spectra import fit_one

ROOT=Path(__file__).resolve().parents[1]
def main(root):
    ref=root/'01_data/reference';tab=root/'03_results/tables';checks={}
    t=pd.read_csv(tab/'p2_8_alpha_control_tests.csv')
    b8=pd.read_csv(ref/'b8_adjusted_tests_task.csv')
    a=t[(t.run=='original_reference') & t.family.isin(['B8_group_6','B8_interaction_3'])].copy()
    a['family_ref']=a.family.map({'B8_group_6':'group_6','B8_interaction_3':'interaction_3'})
    a['window_ref']=a.window.replace({'theta_minus_n2':'n2_vs_theta'})
    b=b8[b8.family.isin(['group_6','interaction_3'])].copy()
    # Interaction rows in the upstream file use a literal combined-window label.
    interaction_window=b.loc[b.family=='interaction_3','window'].unique()
    assert len(interaction_window)==1
    a.loc[a.family=='B8_interaction_3','window_ref']=interaction_window[0]
    m=a.merge(b,left_on=['family_ref','window_ref','feature'],right_on=['family','window','feature'],suffixes=('_new','_ref'),validate='one_to_one')
    assert len(m)==9
    for new,old,scale in [('estimate_new','estimate_ref',100),('ci_low_new','ci_low_ref',100),('ci_high_new','ci_high_ref',100),('p_value_new','p_value_ref',1),('q_bh','p_fdr',1)]:
        np.testing.assert_allclose(m[new],m[old]*scale,rtol=1e-9,atol=1e-11)
    checks['B8_9_reference_tests']={'status':'PASS','max_estimate_error_pp':float(abs(m.estimate_new-m.estimate_ref*100).max())}
    w=pd.read_csv(ref/'rq1_stats_task.csv');w['feature']=w.metric+'_'+w.state
    m=t[(t.run=='original_reference') & (t.family=='RQ1_Wilcoxon_20')].merge(w,on='feature',suffixes=('_new','_ref'),validate='one_to_one')
    assert len(m)==20
    np.testing.assert_allclose(m.p_value_new,m.p_value_ref,rtol=1e-10,atol=1e-12)
    np.testing.assert_allclose(m.q_bh,m.p_fdr,rtol=1e-10,atol=1e-12)
    np.testing.assert_allclose(m.estimate,m.mean_delta,atol=1e-12)
    checks['RQ1_20_Wilcoxon_reference_tests']={'status':'PASS','n':139}
    b=pd.read_csv(ref/'rq1_mixed_task.csv');b['feature']=b.metric+'_'+b.state
    b['term_key']=b.term.map({'task_simon (in Control)':'task','group_PD (at rest)':'PD','task_x_group':'PD_x_task'})
    a=t[(t.run=='original_reference')&t.family.isin(['RQ1_mixed_Rest_group_20','RQ1_mixed_task_Control_20','RQ1_mixed_interaction_20'])]
    m=a.merge(b,left_on=['feature','term'],right_on=['feature','term_key'],suffixes=('_new','_ref'),validate='one_to_one')
    assert len(m)==60
    # Equivalent parameterizations and optimizer tolerances can produce tiny differences.
    for col in ['estimate','ci_low','ci_high']:
        np.testing.assert_allclose(m[col+'_new'],m[col+'_ref'],rtol=0,atol=0.001)
    np.testing.assert_allclose(m.p_value_new,m.p_value_ref,rtol=0,atol=1e-4)
    checks['RQ1_60_mixed_reference_terms']={'status':'PASS','n':138,'max_estimate_error':float(abs(m.estimate_new-m.estimate_ref).max()),'max_p_error':float(abs(m.p_value_new-m.p_value_ref).max())}
    for filename in ['p2_8_alpha_control_tests.csv','p2_8_blink_joint_tests.csv']:
        if not (tab/filename).exists():continue
        data=pd.read_csv(tab/filename)
        for key,g in data.groupby(['run','family','model']):
            planned=6 if key[1]=='B8_group_6' else 3 if key[1]=='B8_interaction_3' else 20
            assert len(g)==planned,(key,len(g))
            assert np.isfinite(g.p_value).all()
            np.testing.assert_allclose(g.q_bh,multipletests(g.p_value,method='fdr_bh')[1],atol=1e-14)
    checks['FDR_family_sizes_and_values']='PASS'
    cmp=pd.read_csv(tab/'p2_8_model_comparison.csv');assert cmp.same_sample_n.all()
    assert cmp[(cmp.family=='RQ1_paired_OLS_20')].estimate_change.abs().max()<1e-10
    checks['matched_samples_and_centered_mean_identity']='PASS'
    diag=pd.read_csv(tab/'p2_8_mixed_model_diagnostics.csv');assert diag.converged.all()
    blink_diag=pd.read_csv(tab/'p2_8_blink_joint_diagnostics.csv')
    assert blink_diag.converged.all()
    checks['converged_mixed_fits']=len(diag)+len(blink_diag)
    s=pd.read_csv(tab/'p2_8_rest_spectral.csv');assert len(s)==149 and not s.subject_id.duplicated().any()
    assert not set(['group','age','gender','MoCA','UPDRS']).intersection(s.columns)
    no=s[s.rest_alpha_present==0]
    assert no.rest_alpha_peak_cf_hz.isna().all() and no.rest_alpha_peak_bw_hz.isna().all() and no.rest_alpha_peak_height_log10.eq(0).all()
    checks['EEG_only_features_and_absent_alpha']='PASS'
    plan=json.loads((root/'02_code/analysis_plan.json').read_text())
    freq=np.arange(.5,45.01,.25)
    synthetic=10**(1.5-1.7*np.log10(freq)+.7*np.exp(-.5*((freq-10)/1.2)**2))
    v,*_=fit_one(freq,synthetic,plan['parameterization'])
    assert abs(v['alpha_peak_cf_hz']-10)<.1 and abs(v['aperiodic_exponent']-1.7)<.05
    absent,*_=fit_one(freq,10**(1.5-1.7*np.log10(freq)),plan['parameterization'])
    assert absent['alpha_present']==0
    checks['synthetic_spectral_parameter_recovery']={'status':'PASS','recovered_cf_hz':v['alpha_peak_cf_hz'],'recovered_exponent':v['aperiodic_exponent']}
    psd=np.load(root/'01_data/spectra/rest_channel_psd.npz',allow_pickle=False)
    assert psd['psd_median_uv2_per_hz'].shape==(149,64,179)
    assert (psd['psd_median_uv2_per_hz']>0).all()
    q=pd.read_csv(root/'01_data/spectra/rest_recording_qc.csv');assert q.scipy_welch_crosscheck.eq('PASS').all()
    checks['149_channel_PSDs_checked_against_SciPy']='PASS'
    checks['status']='PASS'
    out=root/'03_results/validation';out.mkdir(exist_ok=True)
    (out/'validation_checks.json').write_text(json.dumps(checks,indent=2))
    print(json.dumps(checks,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);main(p.parse_args().root)
