"""Audit archived extraction provenance and compare processing with the current task.

No EEG back-fitting is performed. Uses standard library and NumPy only;
the archived config is read as text, and S4's machine-readable metadata
provides the processing values that the historical runner enforces.
"""
from pathlib import Path
import json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hash_object(v):return hashlib.sha256(json.dumps(v,sort_keys=True,ensure_ascii=True).encode()).hexdigest()
def main():
    ctx=ROOT/'02_code/source_reference/extraction_context'
    ref=ctx/'reference/seonwoo_state_probabilities.npz';runner=ctx/'run_reextract.py'
    with np.load(ref) as z:meta=json.loads(str(z['metadata_json']));states=z['state_names'].tolist()
    expected={'factor':10,'half_window_size':10,'min_segment_length':5,'reject_edges':True}
    assert meta['backfit']==expected and meta['bandpass_hz']==[2.,20.] and meta['resample_hz']==250
    assert meta['analysis_window_ms']==[-200,800] and states==list('ABCDE')
    checks=[]
    for f in sorted((ROOT/'01_data/labels').glob('*.npz')):
        with np.load(f) as z:m=json.loads(str(z['metadata_json']));fingerprint=str(z['fingerprint'])
        run=hash_object({'s4':m['pipeline_signature'],'runner':sha(runner),'reference':sha(ref)})
        assert run==m['run_signature'],f'{f.stem}: extraction runner/reference do not match recorded run'
        assert hash_object({'run':run,'input_sha256':m['input_sha256']})==fingerprint
        checks.append({'subject_id':f.stem,'run_signature_matches_archived_runner_and_reference':True,'fingerprint_matches':True})
    result={'status':'PASS','subjects':len(checks),'processing':{'bandpass_hz':meta['bandpass_hz'],
        'resample_hz':meta['resample_hz'],'backfit':meta['backfit'],'state_order':states,'analysis_window_ms':meta['analysis_window_ms']},
        'extraction_order':'Full original epoch -> filter -> resample -> back-fit -> crop; inspected process_subject in archived notebook.',
        'runner_sha256':sha(runner),'reference_sha256':sha(ref),'template_sha256':sha(ctx/'results/templates/templates_K5.fif'),
        'raw_EEG_refitted':False,'pipeline_signature_note':'Historical signatures include machine-specific configuration paths. Run signatures are verified from their recorded pipeline signatures, exact runner bytes and exact reference bytes; the current machine does not regenerate the historical pipeline signature.',
        'subjects_checked':checks}
    out=ROOT/'03_results/validation/extraction_provenance_check.json';out.write_text(json.dumps(result,indent=2))
    print('EXTRACTION_PROVENANCE_PASS',len(checks))
if __name__=='__main__':main()
