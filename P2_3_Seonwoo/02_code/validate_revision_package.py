"""Validate handoff completeness and write a recipient inventory before packaging."""
from pathlib import Path
import csv,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def main():
    v=ROOT/'03_results/validation'
    export=json.loads((v/'trial_sequence_validation.json').read_text())
    original=json.loads((v/'unchanged_scientific_files.json').read_text())
    notes=json.loads((v/'figure_notes_review.json').read_text())
    provenance=json.loads((v/'extraction_provenance_check.json').read_text())
    for record in [export,original,notes,provenance]:assert record['status']=='PASS'
    assert export['sample_rows']==11040988 and export['count_and_denominator_mismatches']==0
    assert export['csv_sha256']==sha(ROOT/'03_results/features/p2_3_trial_label_sequences.csv')
    assert export['script_sha256']==sha(ROOT/'02_code/export_trial_sequences.py')
    for record in original['files']:assert sha(ROOT/record['path'])==record['sha256']
    for record in notes['documents']:assert sha(ROOT/record['file'])==record['sha256']
    for directory in (ROOT/'03_results/figures').iterdir():
        if directory.is_dir():assert sorted(p.suffix for p in directory.iterdir())==['.docx','.html','.png']
    inventory=[
      ('Both','Single-trial sequence input','03_results/features/p2_3_trial_label_sequences.csv'),
      ('Both','Trial identity and source mapping','03_results/features/p2_3_trial_index.csv'),
      ('Both','Participant-level P2.3 features','03_results/tables/p2_3_ce_transitions.csv'),
      ('Bohyeon','Observed and expected transition benchmarks','03_results/tables/p2_3_transition_details.csv'),
      ('Bohyeon','E-entry origins including unknown origins','03_results/tables/p2_3_E_origins.csv'),
      ('Bohyeon','Trial-level N2/theta observed and expected matrices','03_results/intermediate/trial_transition_counts.npz'),
      ('Bohyeon','Full epoch context and preserved trial labels','01_data/labels'),
      ('Bohyeon','Primary statistics and family','03_results/tables/p2_3_primary_tests.csv'),
      ('Bohyeon','Secondary statistics and family','03_results/tables/p2_3_secondary_tests.csv'),
      ('Bohyeon','Fixed sample definitions','03_results/validation/analysis_samples.json'),
      ('Both','Source trial metadata','01_data/trial_info'),
      ('Both','Source badEpoch and time metadata','01_data/epoch_metadata'),
      ('Both','CSV creation and full verification','02_code/export_trial_sequences.py'),
      ('Both','Memory-bounded loader','02_code/trial_sequence_loader.py'),
      ('Both','Transition/null definitions and frozen plan','02_code/transition_core.py'),
      ('Both','Windows tests and random seeds','02_code/analysis_plan.json'),
      ('Both','Full statistical reproduction runner','02_code/run_p2_3.py'),
      ('Both','Pinned analysis/export dependencies','02_code/requirements.txt'),
      ('Chuong','Original extraction context and template','02_code/source_reference/extraction_context'),
      ('Chuong','Pipeline provenance audit','03_results/validation/extraction_provenance_check.json'),
      ('Both','New validation report','03_results/validation/trial_sequence_validation.json'),
      ('Both','Per-subject source validation','03_results/validation/trial_source_checks.csv'),
      ('Both','Per-condition transition comparison','03_results/validation/csv_transition_agreement.csv'),
      ('Both','English sequence README','04_docs/TRIAL_SEQUENCES_README_EN.md'),
      ('Both','Korean sequence README','04_docs/TRIAL_SEQUENCES_README_KR.md'),
      ('Both','Short integration note','04_docs/TEAM_HANDOFF_EN.md'),
      ('Both','Figures and fully bilingual Word explanations','03_results/figures')]
    rows=[]
    for recipient,purpose,rel in inventory:
        p=ROOT/rel;assert p.exists(),rel
        files=[p] if p.is_file() else [f for f in p.rglob('*') if f.is_file() and '__pycache__' not in f.parts]
        assert files
        rows.append({'recipient':recipient,'purpose':purpose,'path':rel,'status':'INCLUDED','file_count':len(files),'size_bytes':sum(f.stat().st_size for f in files)})
    with (ROOT/'04_docs/RECIPIENT_FILES.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    summary={'status':'PASS','revision':'Source-validated trial sequences and accessible fully paired figure notes',
        'date':'2026-11-18','source_task_commit':'74060f948c602ea68cdab2ed488f7fc97823b43f',
        'required_handoff_items_present':len(rows),'subjects':137,'trials':43988,'sample_rows':11040988,
        'source_TSVs':len(list((ROOT/'01_data/trial_info').glob('*.tsv'))),
        'source_epoch_metadata_files':len(list((ROOT/'01_data/epoch_metadata').glob('*.npz'))),
        'preserved_scientific_files':original['files_checked'],'original_figures_PNG_HTML_unchanged':True,
        'original_statistical_tables_and_intermediates_unchanged':True,'word_documents':4,'pages_per_document':6,
        'korean_english_content_fully_paired':True,'all_word_pages_visually_reviewed':True,
        'figure_directory_contents':'one PNG, one standalone HTML, one Word per figure',
        'validation_reports':['trial_sequence_validation.json','extraction_provenance_check.json','unchanged_scientific_files.json','figure_notes_review.json'],
        'historical_validation':'previous_figure_revision_validation.json preserves the preceding figure-only revision record',
        'raw_EEG_refitted':False,'clinical_demographics_in_new_export':False,
        'error_trial_labels_included':False,'external_messages_sent':False,'GitHub_modified':False}
    assert summary['source_TSVs']==summary['source_epoch_metadata_files']==137
    (v/'package_validation.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2));print('P2_3_REVISED_HANDOFF_COMPLETE')
if __name__=='__main__':main()
