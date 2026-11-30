"""Optional local extension. NOT executed on raw EEG during this delivery.
Extract archived S4 code/templates from P2.3; refit errors and verify against
stored correct labels for every participant before pooling. Only aggregates saved.
"""
import argparse, tempfile, zipfile, sys, json, io
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
from run_p2_5 import cov, fe

def main():
    p=argparse.ArgumentParser();p.add_argument('--p23',type=Path,required=True);p.add_argument('--dataset-root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--batch-size',type=int,default=16);a=p.parse_args();assert a.batch_size>0
    with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(a.p23) as z:
        prefix='P2_3_Seonwoo/02_code/source_reference/extraction_context/'
        root=Path(tmp)
        for name in z.namelist():
            if name.startswith(prefix) and not name.endswith('/'):
                rel=Path(name[len(prefix):]); assert '..' not in rel.parts and not rel.is_absolute(); dest=root/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(name))
        sys.path.insert(0,str(root)); from src import io as pio,microstates as ms
        import mne,yaml
        cfg=yaml.safe_load((root/'config.yaml').read_text());cfg['paths']['data_root']=str(a.dataset_root.resolve());cfg['paths']['results']=str(root/'results');templates=ms.load_templates(5,cfg);assert list(templates.cluster_names)==list('ABCDE')
        def refit(ep,idx):
            labs=[];times=None
            for start in range(0,len(idx),a.batch_size):
                take=idx[start:start+a.batch_size];chunk=ep.copy();chunk['data']=ep['data'][take];chunk['bad_epoch']=ep['bad_epoch'][take];assert np.isfinite(chunk['data']).all()
                montage='colin27_1005' if 'colin27_1005' in mne.channels.get_builtin_montages() else 'standard_1005'
                inst=pio.epochs_to_mne(chunk,montage=montage);inst.reorder_channels(list(templates.info['ch_names']));inst.filter(*cfg['preprocessing']['bandpass_hz'],verbose='error');inst.resample(cfg['preprocessing']['resample_hz'],verbose='error');labs.append(ms.backfit(inst,templates,cfg).labels.astype(np.int16));t=np.round(inst.times*1000,6);assert times is None or np.array_equal(times,t);times=t
            return np.concatenate(labs),times
        rows=[];aud=[]
        for name in sorted(n for n in z.namelist() if '/01_data/labels/' in n and n.endswith('.npz')):
            with np.load(io.BytesIO(z.read(name)),allow_pickle=False) as q:
                sid=str(q['subject_id'].item());ep=pio.load_epochs(sid,'Simon','cue',cfg);b=pio.match_trials(ep,pio.load_trials(sid,'Simon',cfg),'cue');idx=q['trial_row_zero_based'];lab=q['labels_full'];t=q['times_ms_full'];valid=b.beh_rt.between(150,1500)&~b.bad_epoch
                assert np.array_equal(np.flatnonzero(valid&b.beh_accuracy.eq(1)),idx)
                # Validate complete correct-label re-extraction, not just a small sentinel.
                new,nt=refit(ep,idx); assert np.array_equal(t,nt) and np.array_equal(lab,new),f'{sid}: historical-label replay differs; stop, investigate environment'
                err=np.flatnonzero(valid&b.beh_accuracy.eq(2)&b.beh_congruentcondition.eq(2));ci=np.flatnonzero(q['trial_condition']==2);li=lab[ci];ri=idx[ci]
                if len(err):
                    el,et=refit(ep,err);assert np.array_equal(t,et);li=np.concatenate([li,el]);ri=np.concatenate([ri,err])
                d=pd.DataFrame({'sid':sid,'error':b.iloc[ri].beh_accuracy.eq(2).astype(int).to_numpy(),'log2_rt':np.log2(b.iloc[ri].beh_rt.to_numpy()),'progress':ri/max(1,len(b)-1),'pre_E':cov(li,t,-200,0,4),'pre_C':cov(li,t,-200,0,2),'late_E':cov(li,t,464,576,4)});rows.append(d);aud.append({'n_correct':len(ci),'n_error':len(err)});print(sid,'replay matched',flush=True)
        d=pd.concat(rows).dropna();g=d.groupby('sid').error.agg(['min','max']);d=d[d.sid.isin(g.index[(g['min']==0)&(g['max']==1)])];res=fe(d,'late_E',['error','log2_rt','pre_E','pre_C','progress'],'error','Late E: error minus correct; fixed subject effects');res['n_error_trials']=int(d.error.sum());a.out.mkdir(parents=True,exist_ok=True);pd.DataFrame([res]).to_csv(a.out/'p2_5_error_EEG_new.csv',index=False);(a.out/'error_EEG_validation.json').write_text(json.dumps({'n_replayed':len(aud),'all_correct_labels_exact':True,'selection':'RT 150–1500 ms, nonbad, incongruent, responded','exploratory':True},indent=2))
if __name__=='__main__':main()
