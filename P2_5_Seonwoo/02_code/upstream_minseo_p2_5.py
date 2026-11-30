#!/usr/bin/env python3
"""P2.5 reproducible follow-up from the user's existing archives.

Inputs: Seonwoo P2.8 handoff.zip (reference group task/microstate/metadata),
Simon original trials.zip, optional Seonwoo P2.3 handoff.zip (cohort),
optional user-owned private trialwise P2.5 CSV (never packaged into team share).

Primary subject-level outcome: incongruent errors / incongruent responded trials.
Primary predictor: Simon minus Rest coverage E, in percentage points.
Covariate-adjusted OLS with HC3 and group-stratified subject bootstrap 2k.
Trial-level error/correct analyses use existing user-owned private table and
only the incongruent responded trials. No raw EEG is claimed to be reprocessed.
"""
import argparse
import io
import json
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm

SEED=42
N_BOOT=2000


def read_zcsv(z,member):
    return pd.read_csv(io.BytesIO(z.read(member)))


def get_data_from_p28(path):
    with zipfile.ZipFile(path) as z:
        root='P2_8_Seonwoo/01_data/reference/'
        ms=read_zcsv(z,root+'microstates_task.csv')
        meta=read_zcsv(z,root+'subjects.csv')
        restclean=read_zcsv(z,root+'microstates_rest_blinkclean.csv')
    assert meta.subject_id.is_unique and ms.subject_id.is_unique and restclean.subject_id.is_unique
    return ms,meta,restclean[['subject_id','rest_cov_E']].rename(columns={'rest_cov_E':'rest_blinkclean_cov_E'})


def get_behaviors_from_simon(path):
    rows=[]
    with zipfile.ZipFile(path) as z:
        files=[f for f in z.namelist() if f.endswith('_task-Simon_trials.tsv')]
        assert len(files)>100
        for fn in sorted(files):
            sid=fn.rsplit('/',1)[-1].split('_task-')[0]
            df=pd.read_csv(io.BytesIO(z.read(fn)),sep='\t')
            cond=df.beh_congruentcondition
            acc=df.beh_accuracy
            d={'subject_id':sid,'n_all_trials':len(df)}
            for name,mask in [('con',cond.eq(1)),('inc',cond.eq(2))]:
                sub=df[mask];resp=sub.beh_accuracy.isin([1,2])
                errors=int(sub.beh_accuracy.eq(2).sum());n=int(resp.sum())
                d[f'err_{name}_count']=errors
                d[f'responded_{name}_count']=n
                d[f'simon_err_{name}']=errors/n if n else np.nan
                d[f'simon_err_{name}_all']=errors/len(sub) if len(sub) else np.nan
            rows.append(d)
    out=pd.DataFrame(rows)
    assert out.subject_id.is_unique
    return out


def p23_cohort(path):
    if not path:return None
    with zipfile.ZipFile(path) as z:
        ids={p.rsplit('/',1)[-1].removesuffix('.npz') for p in z.namelist()
             if '/labels/' in p and p.endswith('.npz')}
    return ids


def fit_ols(df,y,x,covariates,boot=2000):
    fields=[y,x]+covariates
    d=df[fields+['subject_id','group']].replace([np.inf,-np.inf],np.nan).dropna().copy()
    X=sm.add_constant(d[[x]+covariates],has_constant='add')
    result=sm.OLS(d[y].astype(float),X.astype(float)).fit(cov_type='HC3')
    ci=result.conf_int().loc[x]
    # participant bootstrap, stratified by group, exactly one row per participant
    rng=np.random.default_rng(SEED)
    subframes=[p.reset_index(drop=True) for _,p in d.groupby('group')]
    vals=[]
    for _ in range(boot):
        sample=pd.concat([v.iloc[rng.integers(len(v),size=len(v))] for v in subframes],ignore_index=True)
        bx=sm.add_constant(sample[[x]+covariates],has_constant='add')
        try:vals.append(float(np.linalg.lstsq(bx.to_numpy(float),sample[y].to_numpy(float),rcond=None)[0][list(bx.columns).index(x)]))
        except Exception:pass
    bootlo,boothi=np.percentile(vals,[2.5,97.5])
    return {'n':len(d),'n_PD':sum(d.group.eq('PD')),'n_Control':sum(d.group.eq('Control')),
      'predictor':x,'outcome':y,'slope':float(result.params[x]),
      'hc3_se':float(result.bse[x]),'hc3_ci_low':float(ci.iloc[0]),
      'hc3_ci_high':float(ci.iloc[1]),'hc3_p':float(result.pvalues[x]),
      'bootstrap_95_low':float(bootlo),'bootstrap_95_high':float(boothi),
      'bootstrap_n':len(vals),'r_squared':float(result.rsquared)},d


def make_forest(rows,path):
    labels=[r['analysis'] for r in rows]
    fig,ax=plt.subplots(figsize=(9,4.2))
    yp=np.arange(len(rows))
    for i,r in enumerate(rows):
        ax.errorbar(r['slope'],i,xerr=[[r['slope']-r['hc3_ci_low']],[r['hc3_ci_high']-r['slope']]],
                    fmt='o',capthick=1.3,capsize=3)
    ax.axvline(0,c='gray',ls='--',lw=1)
    ax.set_yticks(yp,labels)
    ax.set_xlabel('Error-rate change (percentage points) per +1 pp E change')
    ax.set_title('P2.5 subject-level E change vs incongruent error rate (HC3 95% CI)')
    ax.invert_yaxis();fig.tight_layout();fig.savefig(path,dpi=180);plt.close(fig)


def subject_level(ms,meta,restclean,behavior,ids,pub,private):
    base=(ms.merge(meta,on='subject_id',validate='one_to_one')
            .merge(restclean,on='subject_id',validate='one_to_one',how='left')
            .merge(behavior,on='subject_id',validate='one_to_one'))
    base['delta_E_pp']=base.simon_cov_E-base.rest_cov_E
    base['delta_E_blinkclean_pp']=base.simon_cov_E-base.rest_blinkclean_cov_E
    base['delta_C_pp']=base.simon_cov_C-base.rest_cov_C
    base['error_inc_pp']=100*base.simon_err_inc
    base['error_con_pp']=100*base.simon_err_con
    base['PD']=base.group.eq('PD').astype(int)
    base['male']=base.gender.map({'M':1.,'F':0.})
    base['age_10']=base.age/10.
    base['in_p23']=base.subject_id.isin(ids) if ids else False
    base['is_sex_complete']=base.gender.isin(['M','F'])
    d=base.loc[base.is_sex_complete].dropna(subset=['rest_cov_E','simon_cov_E','error_inc_pp','age_10','male']).copy()
    assert d.subject_id.is_unique
    cov=['PD','age_10','male']
    results=[]
    for name,subset,x in [
        ('Primary: sex-complete paired cohort',d,'delta_E_pp'),
        ('Sensitivity: intersect P2.3 conflict cohort',d.loc[d.in_p23],'delta_E_pp'),
        ('Sensitivity: include ΔC',d,'delta_E_pp'),
        ('Sensitivity: blink-cleaned Rest',d,'delta_E_blinkclean_pp'),
        ('Exploratory: Rest E',d,'rest_cov_E'),
    ]:
        cs=cov+(['delta_C_pp'] if 'ΔC' in name else [])
        res,df=fit_ols(subset,'error_inc_pp',x,cs,boot=N_BOOT)
        res['analysis']=name;res['covariates']=','.join(cs);results.append(res)
    # Only one primary test; others exploratory, not conflated with FDR-confirmatory tests
    main=d[['delta_E_pp','error_inc_pp']].dropna()
    rho,p=stats.spearmanr(main.delta_E_pp,main.error_inc_pp)
    with (private/'subject_level_private_DO_NOT_UPLOAD.csv').open('w') as f:
        base[['subject_id','group','age','gender','rest_cov_E','rest_blinkclean_cov_E','simon_cov_E','delta_E_pp','delta_E_blinkclean_pp','delta_C_pp','error_inc_pp','error_con_pp','err_inc_count','responded_inc_count','in_p23']].to_csv(f,index=False)
    # Controlled handoff only: participants keyed exactly as requested by TEAM_TASKS.md;
    # no group/age/sex or other clinical columns, and never include in the public ZIP.
    base[['subject_id','rest_cov_E','simon_cov_E','delta_E_pp',
          'delta_E_blinkclean_pp','simon_err_inc','simon_err_con',
          'responded_inc_count']].to_csv(private/'p2_5_behavior_link.csv',index=False)
    pd.DataFrame(results).to_csv(pub/'p2_5_subject_E_error_models.csv',index=False,float_format='%.8g')
    make_forest(results[:2],pub/'minseo_p2_5_subject_E_error.png')
    # Assumptions & diagnostic counts
    info={'metadata_subjects':len(meta),'task_feature_subjects':len(ms),'behavior_subjects':len(behavior),
          'complete_rest_simon_E':int(base[['rest_cov_E','simon_cov_E']].notna().all(axis=1).sum()),
          'primary_covariate_complete_subjects':len(d),'primary_group_counts':d.group.value_counts().to_dict(),
          'P2_3_shared_subjects':int(d.in_p23.sum()),
          'unadjusted_spearman_r':float(rho),'unadjusted_spearman_p':float(p),
          'E_coverage_units':'percentage points (0-100), not proportions',
          'error_rate_units':'percentage points (100 * errors/responded)',
          'sample_note':'Primary adjusts for PD status, age, sex; P2.3 intersection is strictly sensitivity',
          'private_file_not_for_public_git':'private_results/subject_level_private_DO_NOT_UPLOAD.csv'}
    (pub/'p2_5_subject_QC_aggregate.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
    return results,info,base


def diff_of_conditions_OLS(t):
    # Subject means of eligible correct trial E coverage by condition; adjusted group effect.
    d=t.loc[t.eligible_correct.astype(bool) & t.beh_congruentcondition.isin([1,2])].copy()
    d['late_E_pp']=100*d.post_464_576_E_cov
    d['pre_E_pp']=100*d.pre_E_cov
    d['pre_C_pp']=100*d.pre_C_cov
    d['log_rt']=np.log(pd.to_numeric(d.beh_rt,errors='coerce'))
    d['group']=d.group.astype(str)
    data=d.groupby(['subject_id','beh_congruentcondition'],as_index=False).agg(
        late_E_pp=('late_E_pp','mean'),pre_E_pp=('pre_E_pp','mean'),pre_C_pp=('pre_C_pp','mean'),
        log_rt=('log_rt','mean'),n=('late_E_pp','count'))
    wide=data.pivot(index='subject_id',columns='beh_congruentcondition',values=['late_E_pp','pre_E_pp','pre_C_pp','log_rt','n'])
    def col(name,c):return wide[(name,c)] if (name,c) in wide.columns else pd.Series(dtype=float)
    w=pd.DataFrame(index=wide.index)
    for key in ['late_E_pp','pre_E_pp','pre_C_pp','log_rt']:
        w['delta_'+key]=col(key,2)-col(key,1)
    w['n_con']=col('n',1)
    w['n_inc']=col('n',2)
    w['min_trials']=pd.concat([w.n_con,w.n_inc],axis=1).min(axis=1)
    return w.reset_index()


def trial_followup(private_csv,meta,pub,p23_ids=None):
    t=pd.read_csv(private_csv)
    assert t[['subject_id','trial_index_zero_based']].drop_duplicates().shape[0]==len(t)
    d=t.merge(meta[['subject_id','age','gender']],on='subject_id',how='left',validate='many_to_one')
    if p23_ids is not None:
        d=d.loc[d.subject_id.isin(p23_ids)].copy()
    d=d.loc[d.gender.isin(['F','M'])].copy()
    # Earlier fixed user analysis cohort only; do not pretend full 137 coverage.
    res=[]
    # Error vs correct in Incongruent: within-participant FE, adjustment for pre-E/C, log RT & trial position.
    x=d.loc[(d.beh_congruentcondition==2)&(d.beh_accuracy.isin([1,2])) & (~d.bad_epoch.astype(bool))].copy()
    x['outcome_late_E_pp']=100*x.post_464_576_E_cov
    x['is_error']=x.beh_accuracy.eq(2).astype(float)
    x['pre_E_pp']=100*x.pre_E_cov
    x['pre_C_pp']=100*x.pre_C_cov
    x['log_rt']=np.log(pd.to_numeric(x.beh_rt,errors='coerce'))
    cols=['outcome_late_E_pp','is_error','pre_E_pp','pre_C_pp','log_rt','trial_progress']
    x=x.replace([np.inf,-np.inf],np.nan).dropna(subset=cols)
    sub_n=x.groupby('subject_id').is_error.agg(['size','sum'])
    valid=set(sub_n.loc[(sub_n['sum']>=1) & (sub_n['sum']<sub_n['size'])].index)
    x=x[x.subject_id.isin(valid)].copy()
    assert x.subject_id.nunique()>50
    for c in cols:
        x[c+'_w']=x[c]-x.groupby('subject_id')[c].transform('mean')
    endog=x['outcome_late_E_pp_w']
    xx=x[[a+'_w' for a in ['is_error','pre_E_pp','pre_C_pp','log_rt','trial_progress']]]
    fit=sm.OLS(endog,xx).fit(cov_type='cluster',cov_kwds={'groups':x.subject_id,'use_correction':True})
    ci=fit.conf_int().loc['is_error_w']
    res.append({'analysis':'Within-incongruent error vs correct, participant FE',
                'n_subjects':int(x.subject_id.nunique()),'n_trials':len(x),'n_error_trials':int(x.is_error.sum()),
                'beta_pp':float(fit.params['is_error_w']),'SE':float(fit.bse['is_error_w']),
                'CI_low':float(ci.iloc[0]),'CI_high':float(ci.iloc[1]),'p':float(fit.pvalues['is_error_w']),
                'covariates':'pre E, pre C, log RT, trial progression, participant FE'})
    wide=diff_of_conditions_OLS(d)
    wide=wide.merge(meta[['subject_id','group','age','gender']],on='subject_id',validate='one_to_one')
    wide=wide.loc[(wide.min_trials>=30)&wide.gender.isin(['M','F'])].copy()
    wide['PD']=(wide.group=='PD').astype(int)
    wide['male']=(wide.gender=='M').astype(int)
    wide['age_10']=wide.age/10
    wcols=['PD','age_10','male','delta_log_rt','delta_pre_E_pp','delta_pre_C_pp']
    wd=wide.dropna(subset=['delta_late_E_pp']+wcols)
    xx=sm.add_constant(wd[wcols],has_constant='add')
    mod=sm.OLS(wd.delta_late_E_pp,xx.astype(float)).fit(cov_type='HC3')
    ci=mod.conf_int().loc['PD']
    res.append({'analysis':'Subject-paired late E PD vs Control interaction (adjusted)',
                'n_subjects':len(wd),'n_trials':int((wd.n_con+wd.n_inc).sum()),'n_error_trials':0,
                'beta_pp':float(mod.params.PD),'SE':float(mod.bse.PD),
                'CI_low':float(ci.iloc[0]),'CI_high':float(ci.iloc[1]),'p':float(mod.pvalues.PD),
                'covariates':', '.join(wcols[1:])+'; correct trials only; group difference in condition contrast'})
    # Exploratory two-test family only; does NOT correct the preselected time window.
    _p=np.asarray([r['p'] for r in res]); _order=np.argsort(_p); _q=np.empty(len(_p)); _q[_order]=np.minimum.accumulate((_p[_order]*len(_p)/np.arange(1,len(_p)+1))[::-1])[::-1]
    for r,q in zip(res,np.clip(_q,0,1)):
        r['exploratory_BH_q_2tests']=float(q)
    pd.DataFrame(res).to_csv(pub/'p2_5_trial_followups.csv',index=False,float_format='%.8g')
    info={'trial_source_subjects':int(t.subject_id.nunique()),'late_E_definition':'[464,576) ms among labeled EEG samples',
          'correct_vs_error_restricted':'Incongruent, responded, nonbad; within-subject FE; error and correct both present',
          'correct_vs_error_warning':'Selection of [464,576) window was post-hoc on same data; exploratory',
          'unobserved_sub_C046':'Original user trialwise table covers 136/137 conflict cohort; P2.3 NPZ has correct-only trials and cannot replace error epochs',
          'trial_models':[{'analysis':r['analysis'],'n_subjects':r['n_subjects'],'n_trials':r['n_trials']} for r in res]}
    (pub/'p2_5_trial_QC_aggregate.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
    return res,info


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--p28-zip',required=True,type=Path)
    ap.add_argument('--simon-zip',required=True,type=Path)
    ap.add_argument('--p23-zip',type=Path,required=True)
    ap.add_argument('--trialwise-private',type=Path)
    ap.add_argument('--out',required=True,type=Path)
    args=ap.parse_args()
    pub=args.out/'team_share';pub.mkdir(parents=True,exist_ok=True)
    private=args.out/'private_DO_NOT_UPLOAD';private.mkdir(parents=True,exist_ok=True)
    ms,meta,restclean=get_data_from_p28(args.p28_zip)
    behavior=get_behaviors_from_simon(args.simon_zip)
    ids=p23_cohort(args.p23_zip)
    subj,sqc,_=subject_level(ms,meta,restclean,behavior,ids,pub,private)
    trial,tqc=trial_followup(args.trialwise_private,meta,pub,ids) if args.trialwise_private else ([],{})
    summary={'subject_models':subj,'trial_models':trial,'subject_qc':sqc,'trial_qc':tqc,
             'source':'user-provided P2.8/P2.3 handoff archives, Simon original trial TSV, optional private P2.5 trialwise CSV',
             'analysis_type':'observational exploratory, not independent confirmation',
             'bootstrap':'group-stratified 2000 subject repetitions for OLS effect; HC3 inference',
             'data_release_rule':'Only team_share contains aggregate outputs; do not send private_DO_NOT_UPLOAD to public GitHub'}
    (pub/'P2_5_COMPUTED_SUMMARY.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    print('P2_5_SUBJECT_PASS | N=',sqc['primary_covariate_complete_subjects'])
    if trial:print('P2_5_TRIAL_PASS | N trials=',trial[0]['n_trials'])
    for r in subj:print(r['analysis'],': beta',round(r['slope'],4),'p',round(r['hc3_p'],5),'N',r['n'])
    for r in trial:print(r['analysis'],': beta',round(r['beta_pp'],4),'p',round(r['p'],5),'N',r['n_subjects'])
    print('Team sharing dir:',pub)


if __name__=='__main__':main()
