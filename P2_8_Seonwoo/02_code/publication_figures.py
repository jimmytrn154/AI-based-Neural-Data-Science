"""Four publication figures from saved P2.8 results, without rerunning statistics."""
from pathlib import Path
from io import StringIO
import argparse,html,json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import StrMethodFormatter

ROOT=Path(__file__).resolve().parents[1]
TEAL='#2E7180';CORAL='#C8796A';GRAY='#91969B';INK='#222222'
FIGURES=[('Figure_01_Rest_spectra','Rest spectral parameterization','seonwoo_p2_8_spectral'),
         ('Figure_02_Conflict_adjustment','Conflict contrasts after Rest spectral adjustment','Figure_02_Conflict_adjustment'),
         ('Figure_03_Rest_task_coverage','Rest–task coverage and Rest group differences','Figure_03_Rest_task_coverage'),
         ('Figure_04_Sensitivity','Sensitivity of conflict group contrasts','Figure_04_Sensitivity')]
RUNS=['primary','Pz','global','mean_Welch','all_finite','alpha_detected_CF','Rest_ICA_removed']
RUN_LABELS=['Posterior median','Pz median','Global median','Posterior mean','All finite fits','Alpha detected + CF','Rest ICA removed']

def setup():
    plt.rcParams.update({'font.family':'Liberation Sans','font.size':9,'axes.titlesize':10.5,'axes.titleweight':'bold',
      'axes.labelsize':9,'xtick.labelsize':8.5,'ytick.labelsize':9,'text.color':INK,'axes.labelcolor':INK,
      'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65,'xtick.major.width':.65,
      'ytick.major.width':.65,'svg.fonttype':'path','svg.hashsalt':'p28_final','savefig.facecolor':'white','figure.facecolor':'white'})

def save(fig,root,index):
    folder,title,stem=FIGURES[index];dest=root/'03_results/figures'/folder;dest.mkdir(parents=True,exist_ok=True)
    fig.savefig(dest/(stem+'.png'),dpi=600)
    stream=StringIO();fig.savefig(stream,format='svg',metadata={'Date':None,'Title':title});svg=stream.getvalue();svg=svg[svg.index('<svg'):]
    (dest/(stem+'.html')).write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(title)+'</title><style>html,body{margin:0;background:white}main{max-width:1200px;margin:24px auto;padding:0 16px}svg{display:block;width:100%;height:auto}@media print{main{margin:0;padding:0;max-width:none}@page{margin:10mm}}</style></head><body><main>'+svg+'</main></body></html>')
    texts=[o.get_text() for o in fig.findobj(matplotlib.text.Text) if o.get_text()];plt.close(fig)
    return {'folder':folder,'stem':stem,'title':title,'dpi':600,'visible_text':texts}

def forest_axis(ax,labels,limits):
    ax.set_yticks(np.arange(len(labels))[::-1],labels);ax.set_ylim(-.6,len(labels)-.4)
    ax.set_xlim(*limits);ax.spines['left'].set_visible(False);ax.tick_params(axis='y',length=0,pad=8)
    ax.axvline(0,color='#737373',ls=(0,(3,3)),lw=.8);ax.grid(axis='x',color='#E5E7E8',lw=.5);ax.set_axisbelow(True)
    ax.xaxis.set_major_formatter(StrMethodFormatter('{x:g}'))

def point(ax,r,y,color,marker='o',filled=True):
    ax.plot([r.ci_low,r.ci_high],[y,y],color=color,lw=1.7,zorder=2)
    ax.plot(r.estimate,y,marker=marker,ms=5.8,mec=color,mew=1,mfc=color if filled else 'white',ls='none',zorder=3)

def model_legend(fig,x=.15):
    handles=[Line2D([0],[0],color=GRAY,marker='o',lw=1.5,label='Before spectral adjustment'),
             Line2D([0],[0],color=TEAL,marker='D',lw=1.5,label='After spectral adjustment')]
    fig.legend(handles=handles,loc='upper left',bbox_to_anchor=(x,.88),frameon=False,ncol=2,fontsize=9)

def main(root):
    setup();tab=root/'03_results/tables';t=pd.read_csv(tab/'p2_8_alpha_control_tests.csv')
    s=pd.read_csv(tab/'p2_8_spectral_fits_long.csv');sub=pd.read_csv(root/'01_data/reference/subjects.csv')
    s=s[(s.region=='posterior_median')&s.analysis_qc_pass].merge(sub[['subject_id','group']],on='subject_id')
    models=np.load(root/'03_results/intermediate/rest_spectral_models.npz',allow_pickle=False)
    ids=models['subject_ids'].tolist();freq=models['frequencies_hz'];idx=[ids.index(i) for i in s.subject_id]
    audit=[]
    fig,axes=plt.subplots(2,2,figsize=(7.2,5.7));a,b,c,d=axes.ravel()
    for group,color in [('Control',TEAL),('PD',CORAL)]:
        ix=[ids.index(i) for i in s[s.group==group].subject_id]
        power=models['observed_psd_uv2_per_hz'][0,ix]
        lo,med,hi=np.percentile(power,[25,50,75],axis=0)
        a.fill_between(freq,lo,hi,color=color,alpha=.14,lw=0);a.plot(freq,med,color=color,lw=1.7,label=f'{group} (n = {len(ix)})')
    a.set_yscale('log');a.set_xlim(2,40);a.set_xticks([2,10,20,30,40]);a.set_xlabel('Frequency (Hz)');a.set_ylabel('PSD (µV²/Hz)')
    a.set_title('(a) Posterior Rest spectra',loc='left');a.legend(frameon=False,fontsize=8)
    cand=s[s.alpha_present.eq(1)].copy();cols=['alpha_peak_cf_hz','alpha_peak_height_log10','fit_r_squared']
    score=((cand[cols]-cand[cols].median())/cand[cols].std()).pow(2).sum(axis=1)
    example=cand.loc[score.idxmin()];i=ids.index(example.subject_id)
    b.plot(freq,np.log10(models['observed_psd_uv2_per_hz'][0,i]),color=GRAY,lw=1.15,label='Observed')
    b.plot(freq,models['modeled_log10_psd'][0,i],color=TEAL,lw=1.7,label='Full fit')
    b.plot(freq,models['aperiodic_log10_psd'][0,i],color=INK,lw=1.1,ls='--',label='Aperiodic')
    b.set_xlim(2,40);b.set_xticks([2,10,20,30,40]);b.set_title('(b) Spectral decomposition',loc='left');b.set_xlabel('Frequency (Hz)');b.set_ylabel('log₁₀ PSD');b.legend(frameon=False,fontsize=7.8)
    rng=np.random.default_rng(42)
    for ax,col,title,ylabel in [(c,'alpha_peak_height_log10','(c) Alpha peak height','Height above background (log₁₀)'),(d,'aperiodic_exponent','(d) Aperiodic exponent','Exponent')]:
        for j,(group,color) in enumerate([('Control',TEAL),('PD',CORAL)]):
            v=s.loc[s.group==group,col].to_numpy();ax.scatter(j+rng.uniform(-.13,.13,len(v)),v,s=12,color=color,alpha=.48,edgecolors='none')
            q1,med,q3=np.percentile(v,[25,50,75]);ax.plot([j+.22,j+.22],[q1,q3],color=color,lw=4);ax.plot([j+.16,j+.28],[med,med],color=INK,lw=1.5)
        ax.set_xlim(-.4,1.5);ax.set_xticks([0,1],['Control','PD']);ax.set_ylabel(ylabel);ax.set_title(title,loc='left')
    fig.suptitle(FIGURES[0][1],x=.10,y=.985,ha='left',fontsize=13,fontweight='bold')
    fig.subplots_adjust(left=.10,right=.97,top=.91,bottom=.09,hspace=.52,wspace=.42)
    audit.append(save(fig,root,0));audit[-1]['example_subject_id']=example.subject_id
    audit[-1]['example_selection']='Minimum standardized squared distance to medians of alpha CF, height, and fit R² among QC-passing alpha-detected subjects.'

    fig,axes=plt.subplots(1,2,figsize=(7.2,3.5),sharey=True)
    features=['delta_C','delta_E','D_E_minus_C'];labels=['ΔC','ΔE','ΔE − ΔC']
    for ax,w,title in zip(axes,['n2','theta'],['(a) N2','(b) Theta']):
        for model,off,color,marker in [('baseline',.11,GRAY,'o'),('full',-.11,TEAL,'D')]:
            for k,f in enumerate(features):
                r=t[(t.run=='primary')&(t.family=='B8_group_6')&(t.model==model)&(t.window==w)&(t.feature==f)].iloc[0]
                point(ax,r,2-k+off,color,marker)
        forest_axis(ax,labels,(-6.5,5));ax.set_xticks([-6,-3,0,3]);ax.set_xlabel('PD − Control (pp)');ax.set_title(title+' (n = 111)',loc='left')
    fig.suptitle(FIGURES[1][1],x=.14,y=.98,ha='left',fontsize=13,fontweight='bold');model_legend(fig,.13)
    fig.subplots_adjust(left=.14,right=.97,top=.68,bottom=.18,wspace=.25);audit.append(save(fig,root,1))

    fig,axes=plt.subplots(1,2,figsize=(7.2,3.25),sharey=True)
    for ax,fam,title,xlabel in zip(axes,['RQ1_paired_OLS_20','RQ1_mixed_Rest_group_20'],['(a) Rest–task change (n = 114)','(b) Rest group difference (n = 113)'],['Simon − Rest coverage (pp)','PD − Control coverage (pp)']):
        for model,off,color,marker in [('baseline',.11,GRAY,'o'),('full',-.11,TEAL,'D')]:
            for k,f in enumerate(['cov_C','cov_E']):
                r=t[(t.run=='primary')&(t.family==fam)&(t.model==model)&(t.feature==f)].iloc[0];point(ax,r,1-k+off,color,marker)
        forest_axis(ax,['C','E'],(-8.5,9));ax.set_xticks([-6,-3,0,3,6,9]);ax.set_xlabel(xlabel);ax.set_title(title,loc='left')
    fig.suptitle(FIGURES[2][1],x=.09,y=.98,ha='left',fontsize=13,fontweight='bold');model_legend(fig,.08)
    fig.subplots_adjust(left=.09,right=.98,top=.67,bottom=.20,wspace=.25);audit.append(save(fig,root,2))

    fig,axes=plt.subplots(1,2,figsize=(7.2,4.6),sharey=True)
    labels=[]
    for run,label in zip(RUNS,RUN_LABELS):
        n=int(t[(t.run==run)&(t.family=='B8_group_6')].iloc[0]['n']);labels.append(f'{label}  ·  {n}')
    for ax,w,f,title,color,lim in zip(axes,['n2','theta'],['delta_C','delta_E'],['(a) N2 ΔC','(b) Theta ΔE'],[TEAL,CORAL],[(-.5,5),(-3.5,1)]):
        for j,run in enumerate(RUNS):
            r=t[(t.run==run)&(t.family=='B8_group_6')&(t.model=='full')&(t.window==w)&(t.feature==f)].iloc[0];point(ax,r,6-j,color,filled=r.q_bh<.05)
        forest_axis(ax,labels,lim);ax.set_xlabel('PD − Control (pp)');ax.set_title(title,loc='left')
    handles=[Line2D([0],[0],marker='o',ms=5,color=INK,ls='none',label='q < .05'),Line2D([0],[0],marker='o',ms=5,color=INK,mfc='white',ls='none',label='q ≥ .05')]
    fig.suptitle(FIGURES[3][1],x=.30,y=.98,ha='left',fontsize=13,fontweight='bold')
    fig.legend(handles=handles,loc='upper left',bbox_to_anchor=(.29,.91),frameon=False,ncol=2)
    fig.subplots_adjust(left=.30,right=.97,top=.78,bottom=.14,wspace=.22);audit.append(save(fig,root,3))
    (root/'03_results/validation/figure_audit.json').write_text(json.dumps(audit,indent=2))
    print('PUBLICATION_FIGURES_PASS')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);main(p.parse_args().root)
