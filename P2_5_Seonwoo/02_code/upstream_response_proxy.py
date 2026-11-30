#!/usr/bin/env python3
"""Exploratory RT-aligned C/E coverage from P2.3 cue-locked labelled trials.

NOT a genuine re-epoch/back-fit of response-locked EEG. The label assignments
were computed in cue-locked epochs. This proxy shifts each trial's time axis
using original RT and reports condition differences in RT-relative windows.
Inputs require only the user-provided P2.3 Seonwoo handoff ZIP.
"""
import argparse, io, json, zipfile
from pathlib import Path
import numpy as np,pandas as pd
from scipy import stats
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

WINDOWS=[(-300,-100),(-100,100),(100,300)]
LABELS={'C':2,'E':4}

def analyse_one(npz):
    sid=str(npz['subject_id'].item())
    labels=np.asarray(npz['labels_full'])
    rt=np.asarray(npz['trial_rt_ms'],float)
    cond=np.asarray(npz['trial_condition'],int)
    times=np.asarray(npz['times_ms_full'],float)
    assert labels.shape[0]==rt.size==cond.size and labels.shape[1]==times.size
    assert np.array_equal(np.asarray(npz['state_names']),np.array(list('ABCDE')))
    assert set(np.unique(cond)).issubset({1,2})
    # Mask each trial by RT relative to stimulus onset (cue-locked time zero).
    t_rel=times[None,:]-rt[:,None]
    valid_lab=labels>=0
    rows=[]
    for lo,hi in WINDOWS:
        mask=(t_rel>=lo)&(t_rel<hi)&valid_lab
        n=mask.sum(1)
        for name,code in LABELS.items():
            rate=np.divide((mask&(labels==code)).sum(1),n,
                           out=np.full(len(n),np.nan,dtype=float),where=n>0)
            for k,nm in [(1,'Congruent'),(2,'Incongruent')]:
                x=rate[cond==k]
                rows.append({'subject_id':sid,'state':name,'window':f'{lo} to {hi} ms',
                             'condition':nm,'mean_coverage':float(np.nanmean(x)),
                             'n_trials':int(np.isfinite(x).sum())})
    return rows

def bh_adjust(vals):
    a=np.asarray(vals,float);n=len(a);ix=np.argsort(a);rr=np.empty(n,float)
    rr[ix]=np.minimum.accumulate((a[ix]*n/np.arange(1,n+1))[::-1])[::-1]
    return np.clip(rr,0,1)

def main():
    a=argparse.ArgumentParser();a.add_argument('--p23-zip',type=Path,required=True)
    a.add_argument('--out',type=Path,required=True);v=a.parse_args();v.out.mkdir(parents=True,exist_ok=True)
    rs=[]
    with zipfile.ZipFile(v.p23_zip) as z:
        names=sorted(p for p in z.namelist() if '/labels/' in p and p.endswith('.npz'))
        assert len(names)==137,f'P2.3 input expected 137 files; got {len(names)}'
        for fn in names:
            with np.load(io.BytesIO(z.read(fn)),allow_pickle=False) as q:
                rs.extend(analyse_one(q))
    df=pd.DataFrame(rs);summary=[]
    for (state,win),g in df.groupby(['state','window'],sort=False):
        p=g.pivot(index='subject_id',columns='condition',values='mean_coverage').dropna()
        x=(p.Incongruent-p.Congruent).to_numpy(float)*100 # pp
        assert len(x)>100
        w=stats.wilcoxon(x,alternative='two-sided')
        rng=np.random.default_rng(42);idx=rng.integers(0,len(x),size=(2000,len(x)))
        means=x[idx].mean(1)
        lo,hi=np.percentile(means,[2.5,97.5])
        summary.append({'state':state,'response_window':win,'n_subjects':len(x),
                        'mean_inc_minus_con_pp':float(x.mean()),
                        'median_inc_minus_con_pp':float(np.median(x)),
                        'wilcoxon_p':float(w.pvalue),'bootstrap95_low':float(lo),'bootstrap95_high':float(hi)})
    d=pd.DataFrame(summary);d['BH_q_6tests']=bh_adjust(d.wilcoxon_p)
    d.to_csv(v.out/'p2_5_response_aligned_PROXY_aggregate.csv',index=False,float_format='%.8g')
    # privacy: participant means deliberately not written to the public folder
    f,ax=plt.subplots(figsize=(8,4.1))
    for st,m in [('C','o'),('E','s')]:
        sub=d[d.state==st]
        x=np.arange(len(sub))+(0.14 if st=='E' else -0.14)
        ax.errorbar(x,sub.mean_inc_minus_con_pp,
                    yerr=np.vstack([sub.mean_inc_minus_con_pp-sub.bootstrap95_low,sub.bootstrap95_high-sub.mean_inc_minus_con_pp]),
                    marker=m,label=st,capsize=4)
    ax.axhline(0,c='gray',ls='--');ax.set_xticks(np.arange(3),list(d.response_window.unique()));
    ax.set_ylabel('Incongruent - Congruent coverage (percentage points)')
    ax.set_xlabel('Relative to response (shifted cue-locked labels)')
    ax.set_title('P2.5 exploratory response-aligned proxy, N = 137')
    ax.legend();f.tight_layout();f.savefig(v.out/'minseo_p2_5_response_aligned_PROXY.png',dpi=180);plt.close(f)
    (v.out/'p2_5_response_proxy_LIMITATIONS.md').write_text('''# Interpret with caution\n\n'
        '* **Not a true response-locked back-fitting**: cue-locked smoothed K5 labels are shifted by behavioral RT; different epoch edge / smoothing results are possible.\n'
        '* Only originally retained **correct** trials (P2.3 input), not errors.\n'
        '* Within-person condition differences are exploratory; six comparisons controlled together via BH.\n'
        '* The RT alignment changes which stimulus-locked samples contribute; a condition effect here does not establish or exclude motor confounding.\n'
        '* To confirm a response-related effect: back-fit preprocessed response-locked EEG or continuous recordings on fixed K5 templates, then compare against matched cue-locked analyses.\n''',encoding='utf-8')
    print('P2_5_RESPONSE_PROXY_PASS', len(names), 'subjects')
    print(d.to_string(index=False))

if __name__=='__main__':main()
