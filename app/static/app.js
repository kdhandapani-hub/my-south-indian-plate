'use strict';
let recipes = [];
const $ = s => document.querySelector(s);
const make = (tag,text,cls) => {const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;};
function addRow(side,code='ASC144',amount=1){
 const host=$(`#meal-${side}`);if(host.children.length>=10)return;
 const row=make('div',undefined,'food-row');
 const foodLabel=make('label','Food');const select=make('select');select.setAttribute('aria-label',`Meal ${side.toUpperCase()} food`);
 recipes.forEach(r=>{const o=make('option',r.name+(r.use_status==='hold_for_recipe_review'?' · review needed':''));o.value=r.recipe_id;select.append(o);});select.value=code;foodLabel.append(select);
 const portionLabel=make('label','Reference units');const input=make('input');input.type='number';input.min='0.01';input.max='20';input.step='any';input.value=amount;input.required=true;input.setAttribute('aria-label',`Meal ${side.toUpperCase()} reference units`);portionLabel.append(input);
 const remove=make('button','×','remove');remove.type='button';remove.setAttribute('aria-label','Remove food');remove.onclick=()=>{if(host.children.length>1){row.remove();invalidate();}};
 const note=make('div',undefined,'unit-note');const update=()=>{const r=recipes.find(r=>r.recipe_id===select.value);note.textContent=`1 reference unit = 1 source-defined ${r.source_unit}. ${r.use_status==='hold_for_recipe_review'?'Recipe review required.':'Home portion size is unverified.'}`;note.classList.toggle('review-note',r.use_status==='hold_for_recipe_review');};select.onchange=()=>{update();invalidate();};input.oninput=invalidate;update();row.append(foodLabel,portionLabel,remove,note);host.append(row);
}
function invalidate(){ $('#results').hidden=true; }
function example(){['a','b'].forEach(s=>{$(`#meal-${s}`).replaceChildren();addRow(s,'ASC144',s==='a'?2:3);addRow(s,'ASC167',0.5);});$('#confirm').checked=false;$('#question').value='';$('#error').textContent='';invalidate();}
function meal(side){return [...$(`#meal-${side}`).children].map(row=>({recipe_id:row.querySelector('select').value,source_units:Number(row.querySelector('input').value)}));}
function render(result){
 const box=$('#results');box.replaceChildren();box.append(make('p',result.numeric?'Estimated nutrition':'A little more information','eyebrow'),make('h2',result.title));
 if(result.agent){box.append(make('p',result.agent.status==='complete'?'AI review complete. Calculations and source checks are enforced by the app.':'AI review could not finish. Showing available source checks; no unvalidated model answer is displayed.','notice'));}
 if(result.numeric){const table=make('table');const caption=make('caption','Source recipe estimates · difference is Meal B minus Meal A');caption.className='muted';table.append(caption);const head=make('thead');const tr=make('tr');['Nutrient','Meal A','Meal B','Difference'].forEach(t=>{const th=make('th',t);th.scope='col';tr.append(th);});head.append(tr);table.append(head);const body=make('tbody');
 const names={energy_kcal:'Energy (kcal)',carb_g:'Carbohydrate (g)',protein_g:'Protein (g)',fat_g:'Fat (g)',fibre_g:'Fiber (g)'};
 Object.entries(names).forEach(([key,label])=>{const row=make('tr');const h=make('th',label);h.scope='row';row.append(h);['meal_a','meal_b','delta_b_minus_a'].forEach((part,i)=>{const n=result.numeric[part][key];row.append(make('td',(i===2&&n>0?'+':'')+n.toFixed(1)));});body.append(row);});table.append(body);box.append(table);}
 const ul=make('ul');const order=[...new Set([...(result.highlight_indices||[]),...result.findings.map((_,i)=>i)])];order.forEach(i=>ul.append(make('li',result.findings[i])));box.append(ul);if(result.sources.length){box.append(make('p','Source records','eyebrow'));const links=make('div',undefined,'source-links');result.sources.forEach(s=>{const a=make('a',`${s.name} · ${s.recipe_id} · row ${s.nutrients.row}`);a.href=s.nutrients.url;a.target='_blank';a.rel='noopener noreferrer';links.append(a);});box.append(links);}box.hidden=false;box.scrollIntoView({behavior:'smooth',block:'start'});
}
async function init(){
 try{const statusResponse=await fetch('/api/status');const status=await statusResponse.json();$('#use-ai').disabled=!status.fireworks_configured;$('#ai-status').textContent=status.fireworks_configured?'AI review is available.':'AI is not configured. You can still compare locally.';}catch(e){$('#use-ai').disabled=true;$('#ai-status').textContent='AI availability could not be checked. Local comparison is available.';}
 try{const response=await fetch('/api/recipes');if(!response.ok)throw Error('The recipe library could not be loaded.');recipes=(await response.json()).recipes;example();
 recipes.forEach(r=>{const details=make('details');const summary=make('summary');summary.append(make('strong',r.name),make('span',r.use_status==='hold_for_recipe_review'?'Review needed':'Reference comparison only'));details.append(summary,make('p',`Recipe ${r.recipe_id} · recorded ingredients: ${r.ingredient_names.join(', ')}.`));const ul=make('ul');r.flags.forEach(f=>ul.append(make('li',f)));details.append(ul);const a=make('a','View source ingredient workbook');a.href=r.source_locators.ingredients.url;a.target='_blank';a.rel='noopener noreferrer';details.append(a);$('#recipe-library').append(details);});
 }catch(e){$('#error').textContent=e.message;$('#submit').disabled=true;}
}
$('#comparison').addEventListener('submit',async event=>{event.preventDefault();$('#error').textContent='';$('#submit').disabled=true;try{const response=await fetch($('#use-ai').checked?'/api/agent':'/api/compare',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({meal_a:meal('a'),meal_b:meal('b'),source_units_confirmed:$('#confirm').checked,age_category:$('#age').value,exclusions:[...document.querySelectorAll('[name=exclusion]:checked')].map(x=>x.value),question:$('#question').value})});const result=await response.json();if(!response.ok)throw Error(result.error||'Unable to compare meals.');render(result);}catch(e){$('#error').textContent=e.message;$('#results').hidden=true;}finally{$('#submit').disabled=false;}});
$('#use-ai').onchange=invalidate;
document.querySelectorAll('[data-add]').forEach(b=>b.onclick=()=>{addRow(b.dataset.add);invalidate();});$('#reset').onclick=example;$('#age').onchange=invalidate;$('#confirm').onchange=invalidate;$('#question').oninput=invalidate;document.querySelectorAll('[name=exclusion]').forEach(x=>x.onchange=invalidate);init();
