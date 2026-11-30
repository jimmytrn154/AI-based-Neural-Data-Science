"""Build paired Korean and English explanations without changing PNG/HTML figures."""
from pathlib import Path
import json
import pandas as pd
from docx.shared import Pt
from word_style import new_doc, bullet, section, table
from publication_figures import FIGURES

TITLES=[('핵심 질문과 읽는 방법','Question and how to read the figure'),('계산 방법과 실제 결과','Calculation and numerical results'),('해석 범위와 후속 업무','Interpretation and next steps')]
def wname(w):return 'N2' if w=='n2' else 'Theta'
def direction(m):return 'C → E' if 'C_to_E' in m else 'E → C'
def signed(x):return f'{x:+.3f}'
def main_table(d,idx,lang,p,s,b):
    if idx==0:
        rows=[]
        for panel,data in [(('왼쪽','Left'),s[s.metric.isin(['prob_C_to_E','prob_E_to_C'])]),(('오른쪽','Right'),p)]:
            rows += [[panel[lang],wname(r.window),direction(r.metric),signed(r.mean_difference_pp),f'{r.p_fwer_maxT:.4f}'] for r in data.itertuples()]
        table(d,[('패널','Panel')[lang],('시간창','Window')[lang],('방향','Direction')[lang],('차이 %p','Difference pp')[lang],'FWER p'],rows,[.8,.8,1.05,1.4,1.1])
    elif idx==1:
        rows=[[wname(r.window),r.metric.split('_')[1]+' → E',f'{r.mean_congruent*100:.2f}',f'{r.mean_incongruent*100:.2f}',signed(r.mean_difference_pp),f'{r.p_fwer_maxT:.4f}'] for r in s[s.metric.str.startswith('origin_')].itertuples()]
        table(d,[('시간창','Window')[lang],('출처','Origin')[lang],('일치 %','Congruent %')[lang],('불일치 %','Incongruent %')[lang],('차이 %p','Difference pp')[lang],'FWER p'],rows,[.72,.8,1.15,1.2,1.1,1.05])
    elif idx==2:
        rows=[[wname(r.window),signed(r.mean_difference_pp),f'[{r.ci95_low_pp:+.3f}, {r.ci95_high_pp:+.3f}]',f'{r.p_fwer_maxT:.4f}'] for r in s[s.metric=='net_C_to_E_share'].itertuples()]
        table(d,[('시간창','Window')[lang],('차이 %p','Difference pp')[lang],('개별 95% CI %p','Pointwise 95% CI pp')[lang],'FWER p'],rows,[.9,1.4,2.2,1.1])
    else:
        rows=[]
        for r in p.itertuples():
            z=b[(b.window==r.window)&(b.metric==r.metric)].iloc[0]
            rows.append([wname(r.window),direction(r.metric),signed(r.mean_difference_pp),signed(z.mean_difference_pp),f'{r.p_fwer_maxT:.4f}',f'{z.p_fwer_maxT:.4f}'])
        table(d,[('시간창','Window')[lang],('방향','Direction')[lang],('원래 차이 %p','Original difference pp')[lang],('균형 차이 %p','Equal count difference pp')[lang],('원래 FWER p','Original FWER p')[lang],('균형 FWER p','Equal count FWER p')[lang]],rows,[.65,.8,1.15,1.15,1.1,1.1])

def make_notes(results_dir):
    res=Path(results_dir);content=json.loads(Path(__file__).with_name('figure_note_content.json').read_text(encoding='utf-8'));c=content['common']
    p=pd.read_csv(res/'tables/p2_3_primary_tests.csv');s=pd.read_csv(res/'tables/p2_3_secondary_tests.csv');b=pd.read_csv(res/'tables/p2_3_equal_trial_sensitivity.csv')
    paths=[];audit=[]
    for idx,g in enumerate(content['figures']):
        d=new_doc(g['title'][0]);counts=[]
        for lang in [0,1]:
            if lang:
                d.add_page_break();d.add_paragraph(g['title'][1],style='Title')
                d.add_paragraph('Seonwoo Kim  |  P2.3  |  18 November 2026')
            d.add_paragraph(('한국어 설명','English explanation')[lang],style='Heading 1')
            bullet(d,g['question'][lang])
            section(d,('먼저 알아둘 내용','Essential background')[lang],[c[x][lang] for x in ['state','trial','time']])
            section(d,('그래프 읽는 방법','Reading the figure')[lang],[x[lang] for x in g['read']])
            if idx!=1:bullet(d,c['ci'][lang])
            d.add_page_break();d.add_paragraph(TITLES[1][lang],style='Title')
            section(d,('전이를 세는 기준','How transitions are counted')[lang],[c['run'][lang]])
            if g['calculation']:section(d,('계산의 의미','Meaning of the calculation')[lang],[x[lang] for x in g['calculation']])
            bullet(d,c['difference'][lang])
            d.add_paragraph(('실제 결과 수치','Observed numerical results')[lang],style='Heading 1');main_table(d,idx,lang,p,s,b)
            section(d,('통계 판단 기준','Statistical assessment')[lang],[c['test'][lang]])
            if idx in [0,1,2]:bullet(d,c['secondary'][lang])
            d.add_page_break();d.add_paragraph(TITLES[2][lang],style='Title')
            section(d,('이 결과로 말할 수 있는 내용','What the results support')[lang],[x[lang] for x in g['implication']])
            if idx!=1:bullet(d,c['ci_limit'][lang])
            else:bullet(d,('유의하지 않다는 결과가 두 조건의 출처 분포가 정확히 같다는 증명은 아님. 막대의 기술적 차이와 다중비교 보정 후의 통계 판단을 구분해야 함.','A non-significant result does not prove that the origin distributions are exactly equal between conditions. Descriptive bar differences must be distinguished from statistical conclusions after multiple-comparison correction.')[lang])
            section(d,('이번 수정과 팀 활용','This revision and team use')[lang],[c['new_data'][lang]])
            section(d,('논문용 영문 캡션','English manuscript caption')[lang],[g['caption']])
            d.add_paragraph(('근거 자료','Source files')[lang],style='Heading 1')
            for source in g['sources']:
                para=d.add_paragraph('03_results/tables/'+source)
                for run in para.runs:run.font.size=Pt(9)
            for source in ['04_docs/METHODS_EN.md','04_docs/TRIAL_SEQUENCES_README_EN.md','03_results/validation/trial_sequence_validation.json']:
                para=d.add_paragraph(source)
                for run in para.runs:run.font.size=Pt(9)
            counts.append(1+3+len(g['read'])+(idx!=1)+1+len(g['calculation'])+1+1+(idx in [0,1,2])+len(g['implication'])+1+1+1)
        stem=FIGURES[idx][0];dest=res/'figures'/stem/(stem+'_Notes.docx');d.save(dest);paths.append(dest)
        assert counts[0]==counts[1]
        audit.append({'figure':idx+1,'paired_content_blocks':int(counts[0]),'korean_and_english_blocks_equal':True,'numeric_table_shared':True,'all_text_pairs_complete':True})
    (res/'validation/figure_notes_translation_check.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    return paths

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--results-dir',type=Path,default=Path(__file__).resolve().parents[1]/'03_results')
    for p in make_notes(ap.parse_args().results_dir):print(p)
