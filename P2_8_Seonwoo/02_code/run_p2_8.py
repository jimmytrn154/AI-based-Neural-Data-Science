"""Rest spectral adjustment with matched samples and explicit test families.

Spectral extraction/fitting precede this script. This does not change the shared
GitHub config or replace P2.4 permutation validation.
"""
from __future__ import annotations
import argparse,json,warnings
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.outliers_influence import variance_inflation_factor

ROOT=Path(__file__).resolve().parents[1]
STATES=list('ABCDE');METRICS=['cov','meandur','occ','gev']
FEATURES=['delta_C','delta_E','D_E_minus_C'];WINDOWS=['n2','theta']
SPECTRAL=['alpha_peak_height_log10','aperiodic_exponent','aperiodic_offset_log10']
MODELS={'baseline':[],'alpha_only':SPECTRAL[:1],'aperiodic_only':SPECTRAL[1:],'full':SPECTRAL}

def correct(df):
    df=df.copy();df['q_bh']=np.nan
    for _,g in df.groupby(['run','family','model'],dropna=False,sort=False):
        if g.p_value.isna().any():raise ValueError('A planned test failed; cannot silently shrink its family')
        df.loc[g.index,'q_bh']=multipletests(g.p_value,method='fdr_bh')[1]
    df['reject_bh']=df.q_bh<.05
    return df

def z(v):
    v=np.asarray(v,float);sd=v.std(ddof=0)
    if sd==0:return v*0
    return (v-v.mean())/sd

def base_design(d,covs,group=True):
    x=pd.DataFrame({'const':np.ones(len(d))},index=d.index)
    if group:
        x['PD']=(d.group=='PD').astype(float);x['age']=z(d.age);x['male']=(d.gender=='M').astype(float)
    for cov in covs:x[cov]=z(d[cov])
    if np.linalg.matrix_rank(x)<x.shape[1]:raise ValueError('Rank-deficient model')
    return x

def contrast(fit,weights):
    pars=np.asarray(fit.fe_params if hasattr(fit,'fe_params') else fit.params)
    cov=np.asarray(fit.cov_params())[:len(pars),:len(pars)]
    w=np.asarray(weights,float);b=float(w@pars);se=float(np.sqrt(max(w@cov@w,0)))
    return {'estimate':b,'se':se,'ci_low':b-1.959963984540054*se,
            'ci_high':b+1.959963984540054*se,'p_value':float(2*stats.norm.sf(abs(b/se))) if se>0 else np.nan}

def coef(fit,x,name):
    w=np.zeros(x.shape[1]);w[x.columns.get_loc(name)]=1
    return contrast(fit,w)

def fit_ols(y,x,groups=None):
    return sm.OLS(np.asarray(y,float),x).fit(cov_type='HC3') if groups is None else sm.OLS(np.asarray(y,float),x).fit(cov_type='cluster',cov_kwds={'groups':groups})

def conflict_models(d,run,models):
    rows=[]
    for model,covs in models.items():
        x=base_design(d,covs)
        for window in WINDOWS:
            values={s:d[f'simon_conflict_{window}_{s}']*100 for s in ['C','E']}
            outcomes={'delta_C':values['C'],'delta_E':values['E'],'D_E_minus_C':values['E']-values['C']}
            for feature,y in outcomes.items():
                fit=fit_ols(y,x)
                rows.append({'run':run,'family':'B8_group_6','model':model,'window':window,'feature':feature,
                             'term':'PD_minus_Control','n':len(d),'n_PD':int((d.group=='PD').sum()),'unit':'pp',**coef(fit,x,'PD')})
        # A subject is included in both windows; nuisance slopes may differ by window.
        long=pd.concat([d.assign(theta=float(i)) for i in range(2)],ignore_index=True)
        xi=base_design(long,covs);xi['theta']=long.theta
        xi['PD_x_theta']=xi.PD*long.theta
        for cov in covs:xi[cov+'_x_theta']=xi[cov]*long.theta
        groups=pd.factorize(long.subject_id)[0]
        for feature in FEATURES:
            v=[]
            for w in WINDOWS:
                a=d[f'simon_conflict_{w}_C']*100;b=d[f'simon_conflict_{w}_E']*100
                v.extend((a if feature=='delta_C' else b if feature=='delta_E' else b-a).tolist())
            fit=fit_ols(v,xi,groups)
            rows.append({'run':run,'family':'B8_interaction_3','model':model,'window':'theta_minus_n2','feature':feature,
                         'term':'PD_x_theta','n':len(d),'n_PD':int((d.group=='PD').sum()),'unit':'pp',**coef(fit,xi,'PD_x_theta')})
    return rows

def rest_models(d,run,models):
    rows=[]
    for model,covs in models.items():
        x=base_design(d,covs)
        for metric in METRICS:
            for state in STATES:
                fit=fit_ols(d[f'rest_{metric}_{state}'],x)
                rows.append({'run':run,'family':'Rest_group_20','model':model,'window':'Rest','feature':f'{metric}_{state}',
                             'term':'PD_minus_Control','n':len(d),'n_PD':int((d.group=='PD').sum()),'unit':unit(metric),**coef(fit,x,'PD')})
    return rows

def unit(metric):return {'cov':'pp','gev':'pp','meandur':'ms','occ':'s^-1'}[metric]

def paired_models(d,run,models):
    rows=[]
    for model,covs in models.items():
        x=base_design(d,covs,group=False)
        for metric in METRICS:
            for state in STATES:
                change=d[f'simon_{metric}_{state}']-d[f'rest_{metric}_{state}']
                fit=fit_ols(change,x)
                estimate=coef(fit,x,'const');np.testing.assert_allclose(estimate['estimate'],change.mean(),atol=1e-10)
                rows.append({'run':run,'family':'RQ1_paired_OLS_20','model':model,'window':'Simon_minus_Rest',
                             'feature':f'{metric}_{state}','term':'mean_at_sample_mean_spectra','n':len(d),'unit':unit(metric),**estimate})
    return rows

def mixed_models(d,run,models):
    rows=[];diagnostics=[]
    long=pd.concat([d.assign(task=float(i)) for i in range(2)],ignore_index=True)
    for model,covs in models.items():
        x=base_design(long,covs);x['task']=long.task;x['PD_x_task']=x.PD*long.task
        for cov in covs:x[cov+'_x_task']=x[cov]*long.task
        for metric in METRICS:
            for state in STATES:
                y=np.r_[d[f'rest_{metric}_{state}'],d[f'simon_{metric}_{state}']]
                model_obj=sm.MixedLM(y,x,groups=pd.factorize(long.subject_id)[0])
                fit=None;logs=[]
                for method in ['lbfgs','powell','bfgs']:
                    try:
                        with warnings.catch_warnings(record=True) as caught:
                            warnings.simplefilter('always');candidate=model_obj.fit(reml=False,method=method,maxiter=1000,disp=False)
                        logs.extend(str(a.message) for a in caught)
                        if candidate.converged and np.isfinite(candidate.bse_fe).all():fit=candidate;break
                    except Exception as e:logs.append(method+': '+str(e))
                if fit is None:raise RuntimeError(f'No converged mixed model: {run} {model} {metric} {state}')
                diag={'run':run,'model':model,'feature':f'{metric}_{state}','optimizer':method,'converged':bool(fit.converged),
                      'n':len(d),'log_likelihood':fit.llf,'random_intercept_variance':float(np.asarray(fit.cov_re)[0,0]),'warnings':' | '.join(logs)}
                diagnostics.append(diag)
                for term,family in [('PD','RQ1_mixed_Rest_group_20'),('task','RQ1_mixed_task_Control_20'),('PD_x_task','RQ1_mixed_interaction_20')]:
                    rows.append({'run':run,'family':family,'model':model,'window':'Rest_Simon','feature':f'{metric}_{state}',
                                 'term':term,'n':len(d),'n_PD':int((d.group=='PD').sum()),'unit':unit(metric),**coef(fit,x,term)})
                w=np.zeros(x.shape[1]);w[x.columns.get_loc('task')]=1;w[x.columns.get_loc('PD_x_task')]=float((d.group=='PD').mean())
                rows.append({'run':run,'family':'RQ1_mixed_marginal_change_20','model':model,'window':'Simon_minus_Rest',
                             'feature':f'{metric}_{state}','term':'marginal_task_change','n':len(d),'unit':unit(metric),**contrast(fit,w)})
        print('Mixed models complete:',run,model,flush=True)
    return rows,diagnostics

def group_ready(d):return d[d.group.isin(['Control','PD']) & d.gender.isin(['F','M']) & d.age.notna()].copy().reset_index(drop=True)

def paired_ready(d):
    cols=[f'{task}_{metric}_{state}' for task in ['rest','simon'] for metric in METRICS for state in STATES]
    return d[d.trials_simon.isin(['ok','partial'])].dropna(subset=cols).reset_index(drop=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);args=p.parse_args();root=args.root
    data=root/'01_data';out=root/'03_results';tables=out/'tables';tables.mkdir(parents=True,exist_ok=True)
    subjects=pd.read_csv(data/'reference/subjects.csv');micro=pd.read_csv(data/'reference/microstates_task.csv');conflict=pd.read_csv(data/'reference/conflict.csv')
    spec=pd.read_csv(tables/'p2_8_spectral_fits_long.csv');qc=pd.read_csv(data/'spectra/rest_recording_qc.csv')
    for t in [subjects,micro,conflict,qc]:assert not t.subject_id.duplicated().any()
    raw_conf=conflict.merge(subjects,on='subject_id',validate='one_to_one');raw_conf=group_ready(raw_conf)
    raw_micro=micro.merge(subjects,on='subject_id',validate='one_to_one')
    rows=[];flow=[];membership=[];mixed_diag=[];baseline=conflict_models(raw_conf,'original_reference',{'baseline':[]})
    rows.extend(baseline)
    original_paired=paired_ready(raw_micro)
    # Original Wilcoxon family is retained as an independent reference, not substituted for OLS.
    wrows=[]
    for metric in METRICS:
        for state in STATES:
            change=(original_paired[f'simon_{metric}_{state}']-original_paired[f'rest_{metric}_{state}']).to_numpy()
            test=stats.wilcoxon(change[change!=0],zero_method='wilcox',alternative='two-sided')
            wrows.append({'run':'original_reference','family':'RQ1_Wilcoxon_20','model':'baseline','window':'Simon_minus_Rest',
                          'feature':f'{metric}_{state}','n':len(change),'estimate':change.mean(),'p_value':test.pvalue,'unit':unit(metric)})
    rows.extend(wrows)
    specs=[('primary','posterior_median','quality'),('Pz','Pz_median','quality'),('global','global_median','quality'),
           ('mean_Welch','posterior_mean','quality'),('all_finite','posterior_median','finite'),
           ('alpha_detected_CF','posterior_median','alpha'),('Rest_ICA_removed','posterior_median','ica')]
    primary_conf=None;primary_pair=None
    for run,region,selection in specs:
        s=spec[spec.region==region].copy().merge(qc[['subject_id','rest_n_ic_removed']],on='subject_id',validate='one_to_one')
        mask=s.analysis_qc_pass if selection!='finite' else s.fit_finite & s.recording_qc_pass
        if selection=='alpha':mask &= s.alpha_present.eq(1)
        if selection=='ica':mask &= s.rest_n_ic_removed.gt(0)
        valid=s[mask].copy()
        covs=SPECTRAL+(['alpha_peak_cf_hz'] if selection=='alpha' else [])
        models=MODELS if run=='primary' else {'baseline':[],'full':covs}
        c=group_ready(raw_conf.merge(valid,on='subject_id',validate='one_to_one'))
        m=raw_micro.merge(valid,on='subject_id',validate='one_to_one')
        rest=group_ready(m.dropna(subset=[f'rest_{met}_{state}' for met in METRICS for state in STATES]))
        pair=paired_ready(m);pair_group=group_ready(pair)
        for family,frame in [('spectral',valid),('conflict_group',c),('Rest_group',rest),('paired_change',pair),('paired_group',pair_group)]:
            flow.append({'run':run,'sample':family,'n':len(frame),'n_PD':int((frame.group=='PD').sum()) if 'group' in frame else np.nan,'n_Control':int((frame.group=='Control').sum()) if 'group' in frame else np.nan})
            membership.extend({'run':run,'sample':family,'subject_id':sid} for sid in frame.subject_id)
        rows.extend(conflict_models(c,run,models));rows.extend(rest_models(rest,run,models))
        rows.extend(paired_models(pair,run,{'baseline':[],'full':covs}))
        if run=='primary':
            primary_conf=c;primary_pair=pair_group
            mixed,diag=mixed_models(pair_group,run,{'baseline':[],'full':SPECTRAL});rows.extend(mixed);mixed_diag.extend(diag)
            x=base_design(c,SPECTRAL)
            pd.DataFrame([{'column':col,'VIF':variance_inflation_factor(x.to_numpy(),i)} for i,col in enumerate(x.columns) if col!='const']).to_csv(tables/'p2_8_covariate_vif.csv',index=False)
            c[['subject_id','group','age','gender']+SPECTRAL+['alpha_peak_cf_hz','alpha_present']+[f'simon_conflict_{w}_{s}' for w in WINDOWS for s in ['C','E']]].to_csv(out/'intermediate/primary_conflict_model_input.csv',index=False)
        print('Adjustment run complete:',run,'conflict N=',len(c),flush=True)
    original_group_pair=group_ready(original_paired)
    if set(original_group_pair.subject_id)==set(primary_pair.subject_id):
        original_mixed=[dict(r,run='original_reference') for r in rows if r.get('run')=='primary' and r.get('model')=='baseline' and r.get('family','').startswith('RQ1_mixed')]
    else:
        original_mixed,diag=mixed_models(original_group_pair,'original_reference',{'baseline':[]});mixed_diag.extend(diag)
    rows.extend(original_mixed)
    result=correct(pd.DataFrame(rows));result.to_csv(tables/'p2_8_alpha_control_tests.csv',index=False)
    pd.DataFrame(flow).to_csv(tables/'p2_8_sample_flow.csv',index=False)
    pd.DataFrame(membership).to_csv(tables/'p2_8_sample_membership.csv',index=False)
    pd.DataFrame(mixed_diag).to_csv(tables/'p2_8_mixed_model_diagnostics.csv',index=False)
    keys=['run','family','window','feature','term']
    base=result[result.model=='baseline'].drop(columns='model')
    adjusted=result[result.model=='full'].drop(columns='model')
    comparison=base.merge(adjusted,on=keys,suffixes=('_baseline','_adjusted'),validate='one_to_one')
    comparison['same_sample_n']=comparison.n_baseline.eq(comparison.n_adjusted)
    assert comparison.same_sample_n.all()
    comparison['same_sign']=np.sign(comparison.estimate_baseline)==np.sign(comparison.estimate_adjusted)
    comparison['same_significance_side']=comparison.reject_bh_baseline==comparison.reject_bh_adjusted
    comparison['holds']=comparison.same_sign&comparison.same_significance_side
    comparison['estimate_change']=comparison.estimate_adjusted-comparison.estimate_baseline
    comparison.to_csv(tables/'p2_8_model_comparison.csv',index=False)
    # Check that a single participant does not account for a primary B8 contrast.
    loo=[]
    for sid in primary_conf.subject_id:
        vals=conflict_models(primary_conf[primary_conf.subject_id!=sid].reset_index(drop=True),'leave_one_out',{'full':SPECTRAL})
        q=correct(pd.DataFrame(vals));q['omitted_subject_id']=sid;loo.append(q)
    pd.concat(loo,ignore_index=True).to_csv(tables/'p2_8_leave_one_out.csv',index=False)
    # Source exclusion ledger includes every participant, with reasons preserved.
    ledger=subjects[['subject_id','group','age','gender','trials_simon']].merge(spec[spec.region=='posterior_median'],on='subject_id',validate='one_to_one')
    ledger['sex_complete']=ledger.gender.isin(['F','M'])
    ledger['in_conflict_source']=ledger.subject_id.isin(conflict.subject_id)
    ledger['in_primary_conflict']=ledger.subject_id.isin(primary_conf.subject_id)
    ledger['in_primary_paired_group']=ledger.subject_id.isin(primary_pair.subject_id)
    ledger.to_csv(tables/'p2_8_exclusion_ledger.csv',index=False)
    print('P2_8_ALPHA_CONTROL_PASS',flush=True)

if __name__=='__main__':main()
