"""Generate a documentation summary from saved pilot runs, without new inference."""
from pathlib import Path
import hashlib
import html
import json
import sys


def progress_chart(b,c):
    """Generate a documentation chart from report counts; requires Pillow."""
    from PIL import Image,ImageDraw,ImageFont
    canvas=Image.new('RGB',(1440,900),'#f7f6ef');draw=ImageDraw.Draw(canvas)
    def font(size,bold=False):
        name='Arial Bold.ttf' if bold else 'Arial.ttf'
        return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+name,size)
    def text(x,y,s,size=24,bold=False,color='#243b32'):
        draw.text((x,y),s,font=font(size,bold),fill=color)
    text(80,45,'MY SOUTH INDIAN PLATE  |  WEEK 4',18,True,'#637167')
    text(80,100,'Measured development progress',44,True)
    text(80,167,'Same 12 source-derived pilot cases; initial and revised workflows',23,color='#637167')
    for left,title,values,total in [(80,'Workflow completion',[b['agent_complete'],c['agent_complete']],12),
                                    (780,'Numeric-reference checks',[b['numeric_passes'],c['numeric_passes']],4)]:
        text(left,245,title,28,True)
        draw.line((left,640,left+540,640),fill='#cdd5ca',width=2)
        for i,value in enumerate(values):
            x=left+80+i*240;top=640-int(280*value/total)
            draw.rectangle((x,top,x+120,640),fill=['#a7b49a','#35644a'][i])
            text(x+15,top-46,f'{value}/{total}',29,True)
            text(x-5,655,['Initial v0.1','Revised v0.2'][i],21)
    text(80,740,'Revised run: 12/12 complete traces verified. All 12 behavior reviews remain pending.',24,True)
    text(80,795,'AI-authored development pilot. Workflow and arithmetic results do not establish',22,color='#637167')
    text(80,828,'clinical suitability or replace the final reviewed evaluation dataset.',22,color='#637167')
    canvas.save(ROOT/'docs/screenshots/development-progress.png')

ROOT=Path(__file__).resolve().parents[1]


def main():
    paths=[ROOT/f'eval/results/agent_pilot_{v}.json' for v in ['v0.1','v0.2']]
    baseline,current=[json.loads(p.read_text()) for p in paths]
    if baseline['dataset_sha256']!=current['dataset_sha256']:
        raise ValueError('Pilot runs do not use the same dataset.')
    b,c=baseline['summary'],current['summary']
    esc=html.escape
    rows=''.join(f"<tr><td>{esc(r['case_id'])}</td><td>{esc(r['output']['action'])}</td><td>{esc(r['output']['agent']['status'])}</td><td>{'Pass' if r['numeric_pass'] is True else 'Not scored'}</td><td>{'Verified' if r['output']['agent']['trace']['verified'] else 'Unverified'}</td></tr>" for r in current['results'])
    page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Week 4 development evidence</title>
<style>body{{font:16px/1.6 system-ui;background:#f7f6ef;color:#243b32;margin:0;padding:38px}}main{{max-width:1100px;margin:auto}}h1{{font:42px/1.1 Georgia}}h2{{font-size:22px}}.small{{font-size:13px;color:#637167}}.cards{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}}.card{{background:white;border:1px solid #d7dfd3;padding:20px;border-radius:12px}}strong{{font-size:30px;display:block}}table{{width:100%;border-collapse:collapse;background:white;font-size:13px;margin:20px 0}}th,td{{text-align:left;padding:12px;border-bottom:1px solid #d7dfd3}}.note{{padding:18px;background:#e9efdf;border-left:3px solid #789466}}@media(max-width:700px){{body{{padding:20px}}.cards{{grid-template-columns:1fr}}h1{{font-size:33px}}td,th{{padding:7px;font-size:11px}}}}</style>
<main><p class="small">MY SOUTH INDIAN PLATE · WEEK 4 · NOVEMBER 4, 2026</p><h1>Development progress,<br>with measured evidence.</h1><p>This is a generated summary of saved local pilot reports. It is not a LangSmith UI capture or a clinical validation result.</p>
<div class="cards"><div class="card">Workflow completion<strong>{b['agent_complete']}/12 → {c['agent_complete']}/12</strong>Same source-derived pilot cases</div><div class="card">Numeric references<strong>{c['numeric_passes']}/{c['numeric_cases']}</strong>Calculation checks passed</div><div class="card">Trace verification<strong>{c['verified_traces']}/12</strong>Completed model and tool spans</div></div>
<h2>What changed</h2><p>Two initial requests stopped after model prose instead of a final tool call. Required tool calls and a restricted final step completed both cases in the revised run. Unvalidated model prose was never rendered.</p>
<p class="note">All 12 behavior reviews remain pending. The pilot questions were AI-authored. These development results do not establish clinical suitability or satisfy the final 40-case evaluation requirement.</p>
<h2>Revised pilot: case-level evidence</h2><table><thead><tr><th>Case</th><th>Observed action</th><th>Agent</th><th>Numeric check</th><th>Trace</th></tr></thead><tbody>{rows}</tbody></table>
<h2>Progress toward submission</h2><ul><li>Completed: source audit, five anchor reviews, comparison app, Fireworks tool workflow, and LangSmith trace read-back.</li><li>Completed: 36 regression checks reported in the validation record.</li><li>Pending: human label review, remaining recipe issues, final representative dataset, LangSmith experiments, one-day planner, and demo video.</li></ul>
<p class="small">Source files: eval/results/agent_pilot_v0.1.json and agent_pilot_v0.2.json. Both contain full requests, results and trace links. Model: {esc(current['model'])}. Tokens: {b['reported_total_tokens']:,} → {c['reported_total_tokens']:,}. Dollar cost has not been reconciled. Same dataset SHA-256: {esc(current['dataset_sha256'])}.</p></main></html>'''
    dest=ROOT/'docs/evidence/progress.html';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(page)
    manifest={'generated_from':[{'path':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in paths],
              'dataset_sha256':current['dataset_sha256'],'summary':c,
              'artifact':'docs/evidence/progress.html','status':'development_evidence_not_final_submission'}
    (dest.parent/'progress_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    if '--chart' in sys.argv:
        progress_chart(b,c)
    print('Progress summary and provenance manifest saved.')


if __name__=='__main__': main()
