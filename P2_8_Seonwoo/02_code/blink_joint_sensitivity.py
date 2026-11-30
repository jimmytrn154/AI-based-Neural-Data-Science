"""Supplementary P2.7/P2.8 check, added after the primary fit was inspected.

Replace Rest microstate outcomes with the committed P2.7 blink-cleaned metrics.
The spectral covariates still come from the supplied continuous Rest recordings;
this is NOT a rerun of PSD after the P2.7 time-point masking procedure.
"""
from pathlib import Path
import argparse
import pandas as pd
from run_p2_8 import ROOT,METRICS,STATES,SPECTRAL,group_ready,paired_ready,rest_models,paired_models,mixed_models,correct

def main(root):
    ref=root/'01_data/reference';out=root/'03_results/tables'
    subjects=pd.read_csv(ref/'subjects.csv');micro=pd.read_csv(ref/'microstates_task.csv')
    blink=pd.read_csv(ref/'microstates_rest_blinkclean.csv')
    spec=pd.read_csv(out/'p2_8_spectral_fits_long.csv')
    spec=spec[(spec.region=='posterior_median') & spec.analysis_qc_pass]
    cols=[f'rest_{metric}_{state}' for metric in METRICS for state in STATES]
    micro=micro.drop(columns=cols).merge(blink[['subject_id']+cols],on='subject_id',validate='one_to_one')
    d=micro.merge(subjects,on='subject_id',validate='one_to_one').merge(spec,on='subject_id',validate='one_to_one')
    rest=group_ready(d.dropna(subset=cols));pair=paired_ready(d);pair_group=group_ready(pair)
    models={'baseline':[],'full':SPECTRAL};run='blink_cleaned_microstates'
    rows=rest_models(rest,run,models)+paired_models(pair,run,models)
    mixed,diag=mixed_models(pair_group,run,models);rows+=mixed
    correct(pd.DataFrame(rows)).to_csv(out/'p2_8_blink_joint_tests.csv',index=False)
    pd.DataFrame(diag).to_csv(out/'p2_8_blink_joint_diagnostics.csv',index=False)
    pd.DataFrame([{'sample':name,'subject_id':sid} for name,frame in [('Rest_group',rest),('paired_change',pair),('paired_group',pair_group)] for sid in frame.subject_id]).to_csv(out/'p2_8_blink_joint_membership.csv',index=False)
    print('BLINK_JOINT_SENSITIVITY_PASS',len(rest),len(pair),len(pair_group))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);main(p.parse_args().root)
