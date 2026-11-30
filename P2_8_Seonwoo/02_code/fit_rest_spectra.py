"""Fit periodic and aperiodic Rest spectra with frozen FOOOF 1.1.1 settings."""
from __future__ import annotations
import argparse,json,warnings
from pathlib import Path
import numpy as np
import pandas as pd
with warnings.catch_warnings():
    warnings.simplefilter('ignore',DeprecationWarning)
    from fooof import FOOOF

ROOT=Path(__file__).resolve().parents[1]
REGIONS=('posterior_median','Pz_median','global_median','posterior_mean')

def fit_one(freqs,psd,settings):
    model=FOOOF(peak_width_limits=settings['peak_width_limits_hz'],max_n_peaks=settings['max_n_peaks'],
                min_peak_height=settings['min_peak_height_log10'],peak_threshold=settings['peak_threshold_sd'],
                aperiodic_mode=settings['aperiodic_mode'],verbose=False)
    model.fit(freqs,psd,settings['fit_range_hz'])
    peaks=np.asarray(model.peak_params_).reshape(-1,3)
    alpha=peaks[(peaks[:,0]>=8)&(peaks[:,0]<=13)]
    chosen=alpha[np.argmax(alpha[:,1])] if len(alpha) else np.array([np.nan,0.,np.nan])
    finite=np.isfinite(model.aperiodic_params_).all() and np.isfinite(model.r_squared_) and np.isfinite(model.error_)
    row={'alpha_peak_cf_hz':chosen[0],'alpha_peak_height_log10':chosen[1],
         'alpha_peak_bw_hz':chosen[2],'alpha_present':int(len(alpha)>0),'n_alpha_peaks':len(alpha),
         'aperiodic_offset_log10':model.aperiodic_params_[0],'aperiodic_exponent':model.aperiodic_params_[1],
         'fit_r_squared':model.r_squared_,'fit_mae_log10':model.error_,'n_peaks':len(peaks),
         'fit_finite':finite,'fit_qc_pass':finite and model.r_squared_>=settings['primary_qc']['r_squared_min'] and model.error_<=settings['primary_qc']['mean_absolute_error_max_log10']}
    ff=model.freqs
    ap=model.aperiodic_params_[0]-model.aperiodic_params_[1]*np.log10(ff)
    return row,ff,model.fooofed_spectrum_.copy(),ap,peaks,model.gaussian_params_.copy()

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);args=p.parse_args();root=args.root
    plan=json.loads((root/'02_code/analysis_plan.json').read_text())
    d=np.load(root/'01_data/spectra/rest_channel_psd.npz',allow_pickle=False)
    qc=pd.read_csv(root/'01_data/spectra/rest_recording_qc.csv').set_index('subject_id')
    names=d['channel_names'].tolist();posterior=[names.index(c) for c in plan['spectra']['primary_roi']]
    psds={'posterior_median':d['psd_median_uv2_per_hz'][:,posterior].mean(axis=1),
          'Pz_median':d['psd_median_uv2_per_hz'][:,names.index('Pz')],
          'global_median':d['psd_median_uv2_per_hz'].mean(axis=1),
          'posterior_mean':d['psd_mean_uv2_per_hz'][:,posterior].mean(axis=1)}
    rows=[];fits=[];aps=[];observed=[];peak_records=[]
    for region in REGIONS:
        region_fits=[];region_aps=[];region_observed=[]
        for i,sid in enumerate(d['subject_ids']):
            row,freqs,fit,ap,peaks,gaussians=fit_one(d['frequencies_hz'],psds[region][i],plan['parameterization'])
            row.update(subject_id=sid,region=region,recording_qc_pass=bool(qc.loc[sid,'rest_recording_qc_pass']))
            row['analysis_qc_pass']=row['fit_qc_pass'] and row['recording_qc_pass']
            rows.append(row);region_fits.append(fit);region_aps.append(ap)
            keep=(d['frequencies_hz']>=freqs[0])&(d['frequencies_hz']<=freqs[-1])
            region_observed.append(psds[region][i][keep])
            peak_records.append({'subject_id':str(sid),'region':region,'peak_params_cf_pw_bw':peaks.tolist(),'gaussian_params_cf_height_sd':gaussians.tolist()})
        fits.append(region_fits);aps.append(region_aps);observed.append(region_observed)
        print(f'{region}: {len(region_fits)} fits',flush=True)
    table=pd.DataFrame(rows);out=root/'03_results';(out/'tables').mkdir(parents=True,exist_ok=True)
    table.to_csv(out/'tables/p2_8_spectral_fits_long.csv',index=False)
    primary=table[table.region==REGIONS[0]].drop(columns='region').set_index('subject_id').add_prefix('rest_').reset_index()
    primary.to_csv(out/'tables/p2_8_rest_spectral.csv',index=False)
    (out/'intermediate').mkdir(exist_ok=True)
    np.savez_compressed(out/'intermediate/rest_spectral_models.npz',subject_ids=d['subject_ids'],regions=np.array(REGIONS),frequencies_hz=freqs,
                        observed_psd_uv2_per_hz=np.array(observed),modeled_log10_psd=np.array(fits),aperiodic_log10_psd=np.array(aps))
    (out/'intermediate/all_spectral_peaks.json').write_text(json.dumps(peak_records,indent=2))
    print(table.groupby('region').agg(n=('subject_id','size'),qc_pass=('analysis_qc_pass','sum'),alpha_detected=('alpha_present','sum'),median_r2=('fit_r_squared','median'),median_error=('fit_mae_log10','median')).to_string())
    print('REST_SPECTRAL_PARAMETERIZATION_PASS',flush=True)

if __name__=='__main__':main()
