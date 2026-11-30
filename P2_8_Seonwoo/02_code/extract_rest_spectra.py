"""Build reproducible, channel-level Rest PSD inputs from the original EEGLAB pairs.

Run only when regenerating from the original EEG; run_p2_8.py uses the supplied
PSD arrays directly. No EEG re-referencing, microstate bandpass or ICA is repeated.
"""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.signal import periodogram, welch

ROOT=Path(__file__).resolve().parents[1]

def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def read_eeg(path):
    header=loadmat(path,simplify_cells=True)
    header=header.get('EEG',header)
    nc,nt=int(header['nbchan']),int(header['pnts'])
    binary=path.parent/str(header['data'])
    if binary.stat().st_size != nc*nt*4:
        raise ValueError(f'EEGLAB dimensions do not match binary size: {path.name}')
    data=np.fromfile(binary,dtype='<f4').reshape((nc,nt),order='F')
    channels=[str(c['labels']) for c in header['chanlocs']]
    if len(channels)!=len(set(channels)):raise ValueError('Duplicate channel labels')
    return header,data,channels,binary

def segment_psd(data,sfreq,boundaries):
    nperseg=int(4*sfreq); step=nperseg//2
    starts=np.arange(0,data.shape[1]-nperseg+1,step)
    valid=[]
    for start in starts:
        if any(start < point < start+nperseg for point in boundaries):continue
        if not np.isfinite(data[:,start:start+nperseg]).all():continue
        valid.append(int(start))
    if not valid:raise ValueError('No finite, boundary-free 4-second segments')
    chunks=np.stack([data[:,s:s+nperseg] for s in valid],axis=1).astype(float)
    freqs,power=periodogram(chunks,fs=sfreq,window='hamming',detrend='constant',scaling='density',axis=-1)
    keep=(freqs>=0.5)&(freqs<=45)
    power=power[:,:,keep]
    # Same finite-sample correction as scipy.signal.welch(average='median').
    pairs=2*np.arange(1,(len(valid)-1)//2+1,dtype=float)
    bias=1+np.sum(1/(pairs+1)-1/pairs)
    median=np.median(power,axis=1)/bias
    mean=np.mean(power,axis=1)
    covered=np.zeros(data.shape[1],dtype=bool)
    for start in valid:covered[start:start+nperseg]=True
    return freqs[keep],median,mean,np.asarray(valid),covered.sum()/sfreq

def extract_one(path):
    h,data,channels,binary=read_eeg(path)
    sf=float(h['srate'])
    if sf!=500 or len(channels)!=64:raise ValueError('Unexpected source sampling rate/channel count')
    events=h.get('event',[])
    if isinstance(events,dict):events=[events]
    boundaries=[float(e['latency'])-1 for e in events if str(e.get('type','')).lower()=='boundary']
    freqs,median,mean,starts,seconds=segment_psd(data,sf,boundaries)
    iowa=h.get('etc',{}).get('iowa',{})
    sid=path.name.split('_')[0]
    row={'subject_id':sid,'sfreq_hz':sf,'n_channels':len(channels),'n_samples':data.shape[1],
         'duration_s':data.shape[1]/sf,'usable_unique_s':seconds,'n_welch_segments':len(starts),
         'n_boundaries':len(boundaries),'rest_n_interp':int(iowa.get('nInterp',-1)),
         'rest_n_ic_removed':int(iowa.get('nICremoved',-1)),
         'source_set':path.name,'source_fdt':binary.name,
         'source_set_sha256':sha256(path),'source_fdt_sha256':sha256(binary),
         'rest_recording_qc_pass':seconds>=60 and int(iowa.get('nInterp',99))<=6}
    # Independent library check wherever no internal boundary/non-finite segment was removed.
    expected_count=(data.shape[1]-int(4*sf))//int(2*sf)+1
    if len(starts)==expected_count:
        f,reference=welch(data.astype(float),fs=sf,window='hamming',nperseg=int(4*sf),
                          noverlap=int(2*sf),detrend='constant',average='median',axis=-1)
        np.testing.assert_allclose(median,reference[:,(f>=0.5)&(f<=45)],rtol=1e-12,atol=1e-14)
        row['scipy_welch_crosscheck']='PASS'
    else:row['scipy_welch_crosscheck']='boundary-aware manual segmentation'
    return row,channels,freqs,median,mean,starts

def main():
    p=argparse.ArgumentParser();p.add_argument('--raw-dir',type=Path,required=True)
    p.add_argument('--data-dir',type=Path,default=ROOT/'01_data');p.add_argument('--workers',type=int,default=2)
    args=p.parse_args();files=sorted(args.raw_dir.glob('*_task-Rest_desc-clean_eeg.set'))
    if len(files)!=149:raise ValueError(f'Expected 149 Rest pairs, found {len(files)}')
    records=[]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for i,item in enumerate(pool.map(extract_one,files),1):
            records.append(item)
            if i%25==0:print(f'PSD extraction: {i}/{len(files)}',flush=True)
    ref_ch,ref_freq=records[0][1:3]
    for _,channels,freqs,*_ in records:
        assert channels==ref_ch;np.testing.assert_array_equal(freqs,ref_freq)
    out=args.data_dir/'spectra';out.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(out/'rest_channel_psd.npz',subject_ids=np.array([r[0]['subject_id'] for r in records]),
                        channel_names=np.array(ref_ch),frequencies_hz=ref_freq,
                        psd_median_uv2_per_hz=np.stack([r[3] for r in records]),
                        psd_mean_uv2_per_hz=np.stack([r[4] for r in records]))
    pd.DataFrame([r[0] for r in records]).to_csv(out/'rest_recording_qc.csv',index=False)
    (out/'welch_segment_starts.json').write_text(json.dumps({r[0]['subject_id']:r[5].tolist() for r in records},indent=2))
    print('REST_PSD_EXTRACTION_PASS',flush=True)

if __name__=='__main__':main()
