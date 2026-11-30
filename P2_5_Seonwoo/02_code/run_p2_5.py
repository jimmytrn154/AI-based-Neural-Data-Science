"""Independent P2.5 support on archived correct K5 labels and all trial metadata.
No error EEG is inferred from missing labels. Outputs are aggregate only.
"""
import argparse, io, json, zipfile, hashlib
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
from scipy import stats
from upstream_response_proxy import analyse_one, bh_adjust
ROOT=Path(__file__).resolve().parents[1]
WINDOWS={'pre':(-200,0),'n2':(200,350),'theta':(400,750),'late':(464,576)}

def cov(lab,t,lo,hi,k):
    a=lab[:,(t>=lo)&(t<hi)]; n=(a>=0).sum(1)
    return np.divide(100*(a==k).sum(1),n,out=np.full(len(n),np.nan),where=n>0)

def read(z,p,sep=','): return pd.read_csv(io.BytesIO(z.read(p)),sep=sep)

def load(p23,p28):
    tr=[]; be=[]; proxy=[]; audit=[]
    with zipfile.ZipFile(p28) as z:
        pre='P2_8_Seonwoo/01_data/reference/'
        meta=read(z,pre+'subjects.csv'); ms=read(z,pre+'microstates_task.csv')
    with zipfile.ZipFile(p23) as z:
        pre='P2_3_Seonwoo/01_data/'
        names=sorted(x for x in z.namelist() if x.startswith(pre+'labels/') and x.endswith('.npz'))
        for f in names:
            with np.load(io.BytesIO(z.read(f)),allow_pickle=False) as a:
                sid=str(a['subject_id'].item()); t=a['times_ms_full']; lab=a['labels_full']; idx=a['trial_row_zero_based']; c=a['trial_condition']; rt=a['trial_rt_ms']
                assert list(a['state_names'])==list('ABCDE') and np.isin(lab,[-1,0,1,2,3,4]).all() and len(np.unique(idx))==len(idx)
                b=read(z,pre+'trial_info/'+sid+'_task-Simon_trials.tsv','\t')
                with np.load(io.BytesIO(z.read(pre+'epoch_metadata/'+sid+'_epoch_metadata.npz')),allow_pickle=False) as m: bad=m['bad_epoch']
                assert len(b)==len(bad); b['bad']=bad; b['sid']=sid; b['progress']=np.arange(len(b))/max(1,len(b)-1)
                mask=b.beh_accuracy.eq(1)&~b.bad&b.beh_rt.between(150,1500)
                assert np.array_equal(np.flatnonzero(mask),idx) and np.array_equal(b.iloc[idx].beh_congruentcondition,c) and np.allclose(b.iloc[idx].beh_rt,rt)
                d=pd.DataFrame({'sid':sid,'condition':c,'rt':rt,'progress':b.iloc[idx].progress.to_numpy()})
                for w,(lo,hi) in WINDOWS.items():
                    for st,k in [('C',2),('E',4)]: d[w+'_'+st]=cov(lab,t,lo,hi,k)
                tr.append(d); be.append(b[['sid','beh_accuracy','beh_congruentcondition','beh_rt','bad','progress']]); proxy.extend(analyse_one(a)); audit.append({'n_correct':len(idx),'n_all':len(b),'n_error_qc':int((b.beh_accuracy.eq(2)&~b.bad&b.beh_rt.between(150,1500)&b.beh_congruentcondition.eq(2)).sum())})
    return pd.concat(tr,ignore_index=True),pd.concat(be,ignore_index=True),pd.DataFrame(proxy),meta,ms,audit

def fe(d,y,x,term,label,scale=1):
    d=d[['sid',y]+x].replace([np.inf,-np.inf],np.nan).dropna().copy()
    for col in [y]+x:d[col]=d[col]-d.groupby('sid')[col].transform('mean')
    fit=sm.OLS(d[y],d[x]).fit(cov_type='cluster',cov_kwds={'groups':d.sid,'use_correction':True})
    ci=fit.conf_int().loc[term]
    return {'analysis':label,'n_subjects':d.sid.nunique(),'n_trials':len(d),'estimate':fit.params[term]*scale,'ci_low':ci.iloc[0]*scale,'ci_high':ci.iloc[1]*scale,'p':fit.pvalues[term]}

def main():
    p=argparse.ArgumentParser();p.add_argument('--p23',type=Path,required=True);p.add_argument('--p28',type=Path,required=True);p.add_argument('--out',type=Path,default=ROOT/'03_results');a=p.parse_args();out=a.out/'tables';val=a.out/'validation';out.mkdir(parents=True,exist_ok=True);val.mkdir(parents=True,exist_ok=True)
    tr,b,proxy,meta,ms,audit=load(a.p23,a.p28); assert tr.sid.nunique()==137 and len(tr)==43988
    rows=[];tr['log2_rt']=np.log2(tr.rt)
    for cond,name in [(1,'Congruent'),(2,'Incongruent')]:
        for w in ['n2','theta','late']:
            sub=tr[tr.condition.eq(cond)];rows.append(fe(sub,w+'_E',['log2_rt','pre_E','pre_C','progress'],'log2_rt',f'{name}: {w} E per RT doubling'))
    r=pd.DataFrame(rows);r['q_BH_6']=multipletests(r.p,method='fdr_bh')[1];r.to_csv(out/'p2_5_correct_E_RT_models.csv',index=False)
    # Behavioral check only, same eligibility applied to both response classes.
    x=b[b.beh_accuracy.isin([1,2])&b.beh_rt.between(150,1500)&~b.bad&b.beh_congruentcondition.eq(2)].copy();x['error']=x.beh_accuracy.eq(2).astype(int);x['log2_rt']=np.log2(x.beh_rt)
    eligible=x.groupby('sid').error.agg(['min','max']);x=x[x.sid.isin(eligible.index[(eligible['min']==0)&(eligible['max']==1)])];br=fe(x,'beh_rt',['error','progress'],'error','Incongruent error minus correct RT (ms)');br['n_error_trials']=int(x.error.sum());pd.DataFrame([br]).to_csv(out/'p2_5_behavior_RT_error.csv',index=False)
    # Correct-only group contrast. P2.4 fixed sample (sex-complete 136), not Minseo's 135.
    wide=tr.groupby(['sid','condition']).agg(late_E=('late_E','mean'),pre_E=('pre_E','mean'),pre_C=('pre_C','mean'),log2_rt=('log2_rt','mean'),n=('late_E','count')).unstack()
    w=pd.DataFrame({k:wide[k][2]-wide[k][1] for k in ['late_E','pre_E','pre_C','log2_rt']});w['n_con']=wide.n[1];w['n_inc']=wide.n[2];w=w.reset_index().merge(meta,left_on='sid',right_on='subject_id',validate='one_to_one');w=w[w.gender.isin(['M','F'])&w.n_con.ge(30)&w.n_inc.ge(30)].copy();w['PD']=w.group.eq('PD').astype(int);w['male']=w.gender.eq('M').astype(int);w['age10']=w.age/10
    gr=[]
    for label,cols in [('age/sex',['PD','age10','male']),('age/sex + RT/pre-state',['PD','age10','male','log2_rt','pre_E','pre_C'])]:
        d=w.dropna(subset=['late_E']+cols);fit=sm.OLS(d.late_E,sm.add_constant(d[cols])).fit(cov_type='HC3');ci=fit.conf_int().loc['PD'];gr.append({'model':label,'n_subjects':len(d),'n_PD':int(d.PD.sum()),'n_Control':int((1-d.PD).sum()),'n_correct_trials':int((d.n_con+d.n_inc).sum()),'estimate_pp':fit.params.PD,'ci_low':ci.iloc[0],'ci_high':ci.iloc[1],'p':fit.pvalues.PD})
    pd.DataFrame(gr).to_csv(out/'p2_5_correct_late_E_group.csv',index=False)
    # Independent reproduction of subject level on common available P2.3 cohort.
    beh=[]
    for sid,g in b.groupby('sid'):
        d={'sid':sid}
        for c,n in [(1,'con'),(2,'inc')]:
            v=g[g.beh_congruentcondition.eq(c)];den=v.beh_accuracy.isin([1,2]).sum();d['err_'+n]=100*v.beh_accuracy.eq(2).sum()/den if den else np.nan
        beh.append(d)
    m=pd.DataFrame(beh).merge(meta,left_on='sid',right_on='subject_id').merge(ms[['subject_id','simon_cov_E','rest_cov_E']],on='subject_id');m=m[m.gender.isin(['M','F'])].dropna(subset=['age','err_inc','simon_cov_E','rest_cov_E']).copy();m['delta_E']=m.simon_cov_E-m.rest_cov_E;m['PD']=m.group.eq('PD').astype(int);m['male']=m.gender.eq('M').astype(int);m['age10']=m.age/10;fit=sm.OLS(m.err_inc,sm.add_constant(m[['delta_E','PD','age10','male']])).fit(cov_type='HC3');ci=fit.conf_int().loc['delta_E'];pd.DataFrame([{'n_subjects':len(m),'n_PD':int(m.PD.sum()),'estimate':fit.params.delta_E,'ci_low':ci.iloc[0],'ci_high':ci.iloc[1],'p':fit.pvalues.delta_E}]).to_csv(out/'p2_5_subject_E_error_common.csv',index=False)
    # Replay prior RT-shift proxy on identical correct trials; same RNG and Wilcoxon.
    pr=[]
    for (state,win),g in proxy.groupby(['state','window'],sort=False):
        v=g.pivot(index='subject_id',columns='condition',values='mean_coverage').dropna();z=(v.Incongruent-v.Congruent).to_numpy()*100;rng=np.random.default_rng(42);bs=z[rng.integers(0,len(z),size=(2000,len(z)))].mean(1);lo,hi=np.percentile(bs,[2.5,97.5]);pr.append({'state':state,'response_window':win,'n_subjects':len(z),'mean_inc_minus_con_pp':z.mean(),'median_inc_minus_con_pp':np.median(z),'wilcoxon_p':stats.wilcoxon(z).pvalue,'bootstrap95_low':lo,'bootstrap95_high':hi})
    pr=pd.DataFrame(pr);pr['BH_q_6tests']=bh_adjust(pr.wilcoxon_p);pr.to_csv(out/'p2_5_response_aligned_PROXY_aggregate.csv',index=False)
    old=pd.read_csv(ROOT/'01_data/reference/p2_5_response_aligned_PROXY_aggregate.csv');assert np.allclose(pr.select_dtypes('number'),old.select_dtypes('number'),atol=1e-7,rtol=1e-7)
    oldm=pd.read_csv(ROOT/'01_data/reference/p2_5_subject_E_error_models.csv').iloc[1];assert len(m)==int(oldm.n) and np.isclose(fit.params.delta_E,oldm.slope,atol=1e-7) and np.isclose(fit.pvalues.delta_E,oldm.hc3_p,atol=1e-7)
    qc={'participants':137,'retained_correct_trials':len(tr),'all_trial_table_rows':len(b),'eligible_incongruent_error_trials_with_metadata_only':sum(v['n_error_qc'] for v in audit),'metadata_alignment_checks_pass':137,'sex_complete_group_model_n':len(w),'subject_model_n':len(m),'proxy_prior_reproduced':True,'subject_common_model_prior_reproduced':True,'error_EEG_label_available':False,'new_error_EEG_model_run':False,'source_archives_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [a.p23,a.p28]}}
    (val/'analysis_validation.json').write_text(json.dumps(qc,indent=2)); print(qc);print(pd.DataFrame(rows).to_string(index=False));print(br);print(gr)
if __name__=='__main__':main()
