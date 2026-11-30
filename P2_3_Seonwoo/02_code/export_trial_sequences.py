"""Export true single-trial labels, validate source trial masks, and round-trip CSV.

Run from any directory: python 02_code/export_trial_sequences.py --output-dir exported
No raw EEG or internet is needed. Inputs are immutable label NPZs, original TSVs,
and small badEpoch/time metadata extracts. Statistics are not refitted by export.
"""
from pathlib import Path
import argparse, hashlib, json, platform
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
COLS = ['subject_id','trial','sample','time_ms','label','condition','accuracy','rt_ms']
STATES = np.array(list('ABCDE'))
COND = {1:'congruent',2:'incongruent'}

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def dump(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')

def count_matrix(y):
    a,b=y[:,:-1],y[:,1:]
    ok=(a>=0)&(b>=0)&(a!=b)
    return np.bincount((a[ok]*5+b[ok]).astype(int),minlength=25).reshape(5,5)

def per_trial_matrices(y):
    a,b=y[:,:-1],y[:,1:];ok=(a>=0)&(b>=0)&(a!=b)
    ti=np.broadcast_to(np.arange(len(y))[:,None],a.shape)
    z=ti[ok]*25+a[ok]*5+b[ok]
    return np.bincount(z.astype(int),minlength=len(y)*25).reshape(-1,5,5)

def export(out):
    inputs=ROOT/'01_data';features=out/'features';validation=out/'validation'
    features.mkdir(parents=True,exist_ok=True);validation.mkdir(parents=True,exist_ok=True)
    manifest=pd.read_csv(inputs/'input_manifest.csv').sort_values('subject_id')
    epoch_manifest={x['subject_id']:x for x in json.loads((inputs/'epoch_metadata/source_manifest.json').read_text())}
    dest=features/'p2_3_trial_label_sequences.csv';records=[];indices=[];row_start=0
    with dest.open('w',encoding='utf-8',newline='') as stream:
        for r in manifest.itertuples(index=False):
            f=inputs/r.input_path;assert sha(f)==r.input_npz_sha256
            with np.load(f,allow_pickle=False) as z:
                d={k:z[k] for k in z.files}
            sid=r.subject_id;meta=json.loads(str(d['metadata_json']))
            tsv=inputs/'trial_info'/f'{sid}_task-Simon_trials.tsv'
            assert sha(tsv)==meta['input_sha256'][tsv.name],f'{sid}: source TSV changed'
            tt=pd.read_csv(tsv,sep='\t');rows=d['trial_row_zero_based'].astype(int)
            assert len(np.unique(rows))==len(rows) and np.all(np.diff(rows)>0)
            epoch_path=inputs/'epoch_metadata'/f'{sid}_epoch_metadata.npz'
            assert sha(epoch_path)==epoch_manifest[sid]['metadata_sha256']
            with np.load(epoch_path) as e:
                bad=e['bad_epoch'];original_times=e['times_ms'];shape=e['data_shape']
            assert len(tt)==len(bad)==shape[0]
            assert np.isclose(original_times[0],-1000) and original_times[-1]>=2496
            keep=(tt.beh_accuracy.eq(1)&~bad&tt.beh_rt.between(150,1500)).to_numpy()
            assert np.array_equal(np.flatnonzero(keep),rows),f'{sid}: trial mask mismatch'
            selected=tt.iloc[rows]
            assert np.array_equal(selected.beh_congruentcondition,d['trial_condition'])
            assert np.array_equal(selected.beh_rt,d['trial_rt_ms'])
            assert (selected.beh_accuracy==1).all()
            assert all(int((d['trial_condition']==c).sum())>=40 for c in [1,2])
            assert np.isin(d['labels_full'],[-1,0,1,2,3,4]).all()
            times=d['times_ms_full'];assert np.allclose(times,np.arange(-1000,2500,4),atol=1e-8)
            sample=np.flatnonzero((times>=-200-1e-8)&(times<=800+1e-8))
            assert np.array_equal(sample,np.arange(200,451))
            labels=d['labels_full'][:,sample];n=len(rows);ns=len(sample)
            label_text=np.where(labels<0,'-1',STATES[np.maximum(labels,0)])
            frame=pd.DataFrame({'subject_id':np.repeat(sid,n*ns),'trial':np.repeat(rows,ns),
                'sample':np.tile(sample,n),'time_ms':np.tile(np.rint(times[sample]).astype(int),n),
                'label':label_text.ravel(),'condition':np.repeat([COND[int(v)] for v in d['trial_condition']],ns),
                'accuracy':np.repeat(selected.beh_accuracy.to_numpy(dtype=int),ns),
                'rt_ms':np.repeat(selected.beh_rt.to_numpy(),ns)},columns=COLS)
            frame.to_csv(stream,index=False,header=(row_start==0),lineterminator='\n')
            for i,tr in enumerate(rows):
                indices.append({'subject_id':sid,'trial':int(tr),'source_trial_value':int(tt.iloc[tr]['trial']),
                    'label_npz_trial_index':i,'condition':COND[int(d['trial_condition'][i])],
                    'accuracy':int(selected.iloc[i].beh_accuracy),'rt_ms':float(d['trial_rt_ms'][i]),
                    'bad_epoch':False,'csv_first_data_row_zero_based':row_start+i*ns,'samples':ns,
                    'first_sample':int(sample[0]),'last_sample':int(sample[-1]),'first_time_ms':-200,'last_time_ms':800})
            records.append({'subject_id':sid,'status':'PASS','source_trials':len(tt),'source_bad_epochs':int(bad.sum()),
                'retained_trials':n,'congruent_trials':int((d['trial_condition']==1).sum()),
                'incongruent_trials':int((d['trial_condition']==2).sum()),'exported_rows':n*ns,
                'unlabelled_samples':int((labels<0).sum()),'source_tsv_sha256':sha(tsv),
                'source_tsv_hash_matches_extraction':True,'full_trial_filter_matches':True})
            row_start+=n*ns
    assert len(records)==137 and len(indices)==43988 and row_start==11040988
    pd.DataFrame(indices).to_csv(features/'p2_3_trial_index.csv',index=False)
    pd.DataFrame(records).to_csv(validation/'trial_source_checks.csv',index=False)
    return dest,records

def verify(dest,records,out):
    old=ROOT/'03_results';base=pd.read_csv(ROOT/'01_data/previous_extraction/transition_probabilities.csv')
    base=base.set_index(['subject_id','condition','window','from_state','to_state'])
    details=pd.read_csv(old/'tables/p2_3_transition_details.csv').set_index(['subject_id','condition','window','from_state','to_state'])
    saved=np.load(old/'intermediate/trial_transition_counts.npz',allow_pickle=False)
    reader=pd.read_csv(dest,iterator=True,dtype={'subject_id':str,'trial':np.int32,'sample':np.int16,
        'time_ms':np.int16,'label':str,'condition':str,'accuracy':np.int8,'rt_ms':float},float_precision='round_trip')
    assert reader._engine.names==COLS
    checks=[];cells=0;trial_windows=0;max_prob=0.;max_metric=0.;total=0
    summary=pd.read_csv(old/'tables/p2_3_ce_transitions.csv').set_index('subject_id')
    from transition_core import metric_vector,METRICS,expected_counts
    reference=np.load(ROOT/'02_code/source_reference/extraction_context/reference/seonwoo_state_probabilities.npz')
    max_s4_error=0.;max_expected_error=0.
    for rec in records:
        sid=rec['subject_id'];n=rec['retained_trials'];f=reader.get_chunk(n*251)
        assert len(f)==n*251 and f.subject_id.eq(sid).all()
        with np.load(ROOT/'01_data/labels'/f'{sid}.npz') as z:
            rows=z['trial_row_zero_based'];times=z['times_ms_full'][200:451]
            original=z['labels_full'][:,200:451];cond=z['trial_condition'];rt=z['trial_rt_ms']
        assert np.array_equal(f.trial,np.repeat(rows,251))
        assert np.array_equal(f['sample'],np.tile(np.arange(200,451),n))
        assert np.array_equal(f.time_ms,np.tile(times,n))
        assert np.array_equal(f.condition,np.repeat([COND[int(c)] for c in cond],251))
        assert f.accuracy.eq(1).all() and np.array_equal(f.rt_ms,np.repeat(rt,251))
        label=f.label.map({'-1':-1,**{s:i for i,s in enumerate(STATES)}})
        assert label.notna().all();y=label.to_numpy(dtype=np.int8).reshape(n,251)
        assert np.array_equal(y,original),f'{sid}: CSV changed labels'
        si=int(np.flatnonzero(saved['subject_ids']==sid)[0]);metrics={}
        ri=int(np.flatnonzero(reference['subject_id']==sid)[0])
        for ci,c in enumerate([1,2]):
            ly=y[cond==c];den=(ly>=0).sum(0)
            assert np.array_equal(den,reference['n_labeled'][ri,ci])
            probs=np.stack([(ly==st).sum(0)/den for st in range(5)])
            assert np.allclose(probs,reference['probabilities'][ri,ci],atol=1e-12,rtol=0,equal_nan=True)
            assert np.allclose(np.stack([(ly==st).mean(0) for st in range(5)]),reference['probabilities_all_trials'][ri,ci],atol=1e-12,rtol=0)
            max_s4_error=max(max_s4_error,float(np.nanmax(abs(probs-reference['probabilities'][ri,ci]))))
        for w,(lo,hi) in {'analysis':(-200,800),'n2':(200,350),'theta':(400,750)}.items():
            yw=y[:,(times>=lo)&(times<=hi)];pt=per_trial_matrices(yw)
            if w!='analysis':
                wi=int(np.flatnonzero(saved['window_names']==w)[0]);sel=(saved['subject_index']==si)&(saved['window_index']==wi)
                assert np.array_equal(saved['trial_row_zero_based'][sel],rows)
                assert np.array_equal(saved['condition'][sel],cond)
                assert np.array_equal(saved['observed'][sel],pt)
                fresh_exp=np.stack([expected_counts(t) for t in yw])
                assert np.allclose(fresh_exp,saved['expected'][sel],atol=1e-12,rtol=0)
                max_expected_error=max(max_expected_error,float(np.max(abs(fresh_exp-saved['expected'][sel]))))
                trial_windows+=n
            for c in [1,2]:
                name=COND[c].capitalize();o=count_matrix(yw[cond==c]);den=o.sum(1)
                for a in range(5):
                    for b in range(5):
                        p=base.loc[(sid,name,w,STATES[a],STATES[b])]
                        assert int(p.n_transitions)==o[a,b] and int(p.n_outgoing_from_state)==den[a]
                        prob=o[a,b]/den[a] if den[a] else np.nan
                        assert np.isnan(prob)==np.isnan(p.transition_probability)
                        if np.isfinite(prob):max_prob=max(max_prob,abs(prob-p.transition_probability))
                        if w!='analysis':
                            v=details.loc[(sid,name,w,STATES[a],STATES[b])]
                            assert v.observed_count==o[a,b] and v.total_transitions==o.sum()
                        cells+=1
                if w!='analysis':
                    # Recompute the exact conditional expectation from CSV sequences.
                    exp=fresh_exp[cond==c].sum(0);m=metric_vector(o,exp);metrics[(c,w)]=m
                    for mi,metric in enumerate(METRICS):
                        v=summary.loc[sid,f'simon_{w}_{"con" if c==1 else "inc"}_{metric}']
                        assert np.isclose(v,m[mi],atol=1e-12,rtol=0,equal_nan=True)
                        if np.isfinite(v):max_metric=max(max_metric,abs(v-m[mi]))
                checks.append({'subject_id':sid,'condition':name,'window':w,'status':'PASS',
                    'matrix_cells':25,'count_mismatches':0,'denominator_mismatches':0,'total_transitions':int(o.sum())})
        for w in ['n2','theta']:
            delta=metrics[(2,w)]-metrics[(1,w)]
            for mi,metric in enumerate(METRICS):
                v=summary.loc[sid,f'simon_{w}_delta_{metric}'];assert np.isclose(v,delta[mi],atol=1e-12,rtol=0,equal_nan=True)
                if np.isfinite(v):max_metric=max(max_metric,abs(v-delta[mi]))
        total+=len(f)
    try:
        extra=reader.get_chunk(1);assert len(extra)==0,'Extra CSV rows'
    except StopIteration:pass
    reader.close();assert cells==20550 and trial_windows==87976 and max_prob<1e-12
    validation=out/'validation'
    pd.DataFrame(checks).to_csv(validation/'csv_transition_agreement.csv',index=False)
    report={'status':'PASS','subjects':len(records),'trials':sum(r['retained_trials'] for r in records),
        'sample_rows':total,'samples_per_trial':251,'window_ms':[-200,800],'sampling_hz':250,
        'trial_index':'zero-based original TSV row, matching cue-locked epoch row',
        'sample_index':'zero-based full resampled epoch index, 200..450; time_ms = -1000 + 4*sample',
        'all_source_tsv_hashes_match':True,'all_accuracy_condition_rt_values_match':True,
        'all_source_trial_masks_match_including_badEpoch':True,'all_csv_labels_equal_original_npz':True,
        'unlabelled_samples':sum(r['unlabelled_samples'] for r in records),
        'legacy_transition_cells_checked':cells,'count_and_denominator_mismatches':0,
        'max_probability_absolute_error':float(max_prob),'p2_3_trial_window_matrices_checked':trial_windows,
        'max_subject_feature_absolute_error':float(max_metric),'existing_statistics_recomputed':False,
        'expectation_validation':'Exact conditional expectations recomputed from CSV trial sequences; statistical inputs agree within 1e-12.',
        'max_exact_expected_trial_count_error':max_expected_error,'max_archived_S4_probability_error':max_s4_error,
        'raw_EEG_refitted':False,'raw_epoch_metadata_read_for_all_subjects':True,
        'raw_epoch_signal_hash_rechecked':False,'raw_metadata_note':'Source HDF5 badEpoch/time metadata read; entire EEG signal files were not downloaded or rehashed.',
        'csv_sha256':sha(dest),'csv_size_bytes':dest.stat().st_size,'script_sha256':sha(Path(__file__)),
        'numpy':np.__version__,'pandas':pd.__version__,'python':platform.python_version()}
    dump(validation/'trial_sequence_validation.json',report)
    print(json.dumps(report,indent=2));print('P2_3_TRIAL_SEQUENCE_EXPORT_AND_VALIDATION_PASS')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output-dir',type=Path,default=ROOT/'03_results')
    args=ap.parse_args();dest,records=export(args.output_dir.resolve());verify(dest,records,args.output_dir.resolve())
