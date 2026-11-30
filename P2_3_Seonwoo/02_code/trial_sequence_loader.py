"""Memory-bounded CSV loader for P2.4. Never concatenates different trials.

Example:
    from trial_sequence_loader import iter_trials
    for meta, times_ms, labels in iter_trials(path):
        use = (times_ms >= 200) & (times_ms <= 350)
        trial_labels = labels[use]  # -1 remains a gap, not a state

Codes returned: A=0, B=1, C=2, D=3, E=4, unlabelled=-1.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
DEFAULT=ROOT/'03_results/features/p2_3_trial_label_sequences.csv'

def iter_trials(path=DEFAULT, subject_id=None):
    mapping={'-1':-1,**{s:i for i,s in enumerate('ABCDE')}}
    # Every trial has 251 rows; a multiple-of-251 chunk keeps trials intact.
    for chunk in pd.read_csv(path,chunksize=251*1024,dtype={'label':str}):
        if subject_id is not None:chunk=chunk.loc[chunk.subject_id.eq(subject_id)]
        for (sid,trial),group in chunk.groupby(['subject_id','trial'],sort=False):
            assert len(group)==251 and np.array_equal(group['sample'],np.arange(200,451))
            assert group[['condition','accuracy','rt_ms']].nunique().eq(1).all()
            lab=group.label.map(mapping);assert lab.notna().all()
            yield {'subject_id':sid,'trial':int(trial),'condition':group.condition.iloc[0],
                'accuracy':int(group.accuracy.iloc[0]),'rt_ms':float(group.rt_ms.iloc[0])},group.time_ms.to_numpy(),lab.to_numpy(dtype=np.int8)

if __name__=='__main__':
    import argparse,json
    ap=argparse.ArgumentParser();ap.add_argument('--csv',type=Path,default=DEFAULT);ap.add_argument('--subject')
    args=ap.parse_args();n=0;subjects=set();sample_count=0
    for meta,times,labels in iter_trials(args.csv,args.subject):
        n+=1;sample_count+=len(labels);subjects.add(meta['subject_id'])
    print(json.dumps({'subjects':len(subjects),'trials':n,'samples':sample_count}))
