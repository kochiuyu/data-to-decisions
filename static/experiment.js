(() => {
const el=id=>document.getElementById(id)
const n=Number(el('quick').closest('main').dataset.number)
const lessons={
1:['Which store needs your visit?','You can visit one shop today. A ran out of milk on two days and B on three. A manager says, “Visit B.” What would you ask first?','A kept records for 10 days. How many days at B would make the rates equal?','Days at B',[10,15,40],40],
3:['Will twice as many visits halve the uncertainty?','An audit of 25 randomly chosen stores puts the empty-shelf rate at 12%, give or take 2 percentage points. You want a margin of 1 point. Will 50 stores do?','Keep the estimate at 12%. How narrow is the range?','Stores',[25,50,100],25],
10:['Did alerts earn all seven points?','The empty-shelf rate fell from 18% to 11% at shops using alerts. An AI summary credits alerts for the entire drop. But deliveries improved everywhere. Would you trust the summary?','Other shops started at 13%. What if their rate fell too?','Drop at shops without alerts',[0,3,7],3]}
function bar(label,val,width,left=0,color='#196751'){return '<div class="line"><span>'+label+'</span><b>'+val+'</b></div><div class="track"><i style="left:'+left+'%;width:'+width+'%;background:'+color+'"></i></div>'}
function show(x){

 for(const b of el('pick').querySelectorAll('button'))b.setAttribute('aria-pressed',b.value==x)
 let s='',why=''
 if(n===1){
 let r=300/x, total=500/(10+x)
 s=bar('A · 2 ÷ 10','20%',200/3)+bar('B · 3 ÷ '+x,r+'%',r/0.3,0,'#a65325')
 why=({10:'Visit B. With ten days checked at each shop, B ran out more often.',15:'It’s a tie. Each shop ran out on one day in five.',40:'Visit A. B had more empty days but far more days on record.'})[x]+' Divide empty days by days checked. Across both shops, 5 ÷ '+(10+x)+' = '+total+'%, '+(total>10?'above':'right at')+' the chain’s 10% limit.'
 }
 if(n===3){
 let m=10/Math.sqrt(x),fmt=v=>+v.toFixed(1)
 s=(x===25?'':bar('25 stores','10% to 14%',100,0,'#697e76'))+bar(x+' stores',fmt(12-m)+'% to '+fmt(12+m)+'%',50*m,50-25*m)
 why='Margin ≈ 2 ÷ √(stores ÷ 25) points. '+({25:'Start at 12% and go 2 points either way. Try 50 stores, then 100.',50:'Still too wide. Twice as many stores gives 2 ÷ √2 ≈ 1.4 points. What if you double again?',100:'You’ve reached 1 point. Divide 2 by √4 to see why.'})[x]+(x===25?'':' Halving the margin takes four times as many stores.')+' Assume independent stores in a large chain, unchanged spread and the same confidence level.'
 }
 if(n===10){
 s=bar('With alerts · 18% to 11%','7 points',100)+bar('Without · 13% to '+(13-x)+'%',x+' points',100*x/7,0,'#a65325')
 why='Other shops moved from 13% to '+(13-x)+'%. Without alerts, we’d expect '+(18-x)+'% at the alert shops. The estimated benefit is '+(18-x)+'% − 11% = '+(7-x)+' points. '+({0:'Only here does the full seven-point claim fit.',3:'The summary overlooks the three-point improvement shared by both groups.',7:'Both groups improved equally. There’s no extra drop to credit to alerts.'})[x]+' This method is called difference-in-differences. It assumes both groups would have changed equally without alerts (parallel trends).'
 }
 const open=el('result').querySelector('details[open]')
 const visual=illustrate(n,x)
 el('result').innerHTML=(n===10?visual:s)+'<p class="result">'+why+'</p>'+(n===3?visual:'')
 if(open)el('result').querySelector('details').open=true
}

const [title,lead,q,label,opts]=lessons[n]
const quick=el('quick')
const heading=quick.querySelector('h2')
heading.textContent=title
heading.nextElementSibling.textContent=lead
const example=el('quick-example')
const practice=el('quick-practice')
const region=document.createElement('aside')
region.className='experiment'
region.innerHTML='<div class="pick" id="pick" role="group" aria-labelledby="pick-label"></div><div id="result" aria-live="polite" aria-atomic="true"></div>'
const question=document.createElement('h3')
question.textContent=q
example.replaceChildren(example.querySelector('summary'),question,region,practice)
el('pick').innerHTML='<span id="pick-label">'+label+'</span><div class="pair">'+opts.map(v=>'<button aria-pressed="false" type="button" value="'+v+'">'+v+(n===10?' pts':'')+'</button>').join('')+'</div>'
el('pick').onclick=e=>{if(e.target.tagName==='BUTTON')show(+e.target.value)}
el('result').innerHTML='<p>Predict first, then choose a value to test your idea.</p>'
practice.lastElementChild.insertAdjacentHTML('beforebegin','<p><em>What assumption could change your answer?</em></p>')
})()
