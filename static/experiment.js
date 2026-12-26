(() => {
const el=id=>document.getElementById(id)
const n=Number(el('quick').closest('main').dataset.number)
const lessons={
1:['Which store needs your visit?','Each shop checks the milk shelf once a day. A found it empty twice and B three times. You can visit the shop with the higher share of empty checks. Can you choose yet?','A checked on 10 days. How many days would B need to check for the two rates to tie?','Days at B',[10,15,40],40],
3:['Would twice as many stores halve the margin of error?','An audit of 25 randomly selected stores estimates the average empty-shelf rate at 12%. The margin of error is 2 percentage points, giving a range from 10% to 14%. You want a margin of 1 point. Will 50 stores do?','For planning, keep the estimate at 12%. Which sample gives a range from 11% to 13%?','Stores',[25,50,100],25],
10:['Did alerts account for the whole drop?','After shops started using alerts, their empty-shelf rate fell from 18% to 11%. An AI summary credits alerts with all seven percentage points. Deliveries improved across the chain too. What would you check before trusting the summary?','Shops without alerts started at 13%. If their rate fell by three percentage points, how much credit would you give alerts?','Drop at shops without alerts',[0,3,7],3]}
function bar(label,val,width,left=0,color='#196751'){return '<div class="line"><span>'+label+'</span><b>'+val+'</b></div><div class="track"><i style="left:'+left+'%;width:'+width+'%;background:'+color+'"></i></div>'}
function show(x){

 for(const b of el('pick').querySelectorAll('button'))b.setAttribute('aria-pressed',b.value==x)
 let s='',why=''
 if(n===1){
 let r=300/x, total=500/(10+x)
 s=bar('A · 2 ÷ 10','20%',200/3)+bar('B · 3 ÷ '+x,r+'%',r/0.3,0,'#a65325')
 why=({10:'Visit B. With equal numbers of checks, the larger count gives the higher rate (30% versus 20%). How many more checks at B would bring its rate down to 20%?',15:'It’s a tie. A found the shelf empty on one check in five. Three empty checks at that rate take 3 × 5 = 15 checks.',40:'Visit A. B had four times as many checks. Its three empty checks give a lower rate than A’s two. What if B had checked on only 15 days?'})[x]+'<br><strong>Did the chain meet its 10% limit?</strong> Count each daily check once. Milk was missing on 2 + 3 = 5 of 10 + '+x+' = '+(10+x)+' checks. That’s '+total+'%, '+(total>10?'above':'exactly at')+' the limit.'
 }
 if(n===3){
 let m=10/Math.sqrt(x),fmt=v=>+v.toFixed(1)
 s=(x===25?'':bar('25 stores','10% to 14%',100,0,'#697e76'))+bar(x+' stores',fmt(12-m)+'% to '+fmt(12+m)+'%',50*m,50-25*m)
 why=({25:'Start at 12% and go 2 points either way. A larger sample gives each unusual store less influence, but the new stores vary too. Try 50 stores.',50:'The sample doubled. Divide the old margin by the square root of 2, giving 2 ÷ √2 ≈ 1.4 points. That’s still wider than the goal. Try doubling again.',100:'The sample grew by a factor of 100 ÷ 25 = 4. Since 2 × 2 = 4, √4 = 2. The new margin is 2 ÷ 2 = 1 point. Budget for about 100 stores.'})[x]+'<br><strong>Planning rule.</strong> Divide the old margin by the square root of the sample-size multiplier. Assume independent stores in a large chain, similar variation and the same confidence level.'
 }
 if(n===10){
 why='Shops without alerts '+(x===0?'stayed at 13%':'fell from 13% to '+(13-x)+'%')+'. Assume the alert shops would have changed by the same number of points without alerts (parallel trends). The dashed line applies that change to their starting rate.<br><strong>Expected without alerts</strong> · 18% − '+x+' points = '+(18-x)+'%<br><strong>Estimated reduction</strong> · '+(18-x)+'% − 11% = '+(7-x)+' percentage points.<br>'+({0:'With no improvement elsewhere, the estimate matches the summary.',3:'The summary overlooks three points of shared improvement.',7:'The lines overlap. Both groups improved equally, leaving no extra drop to credit to alerts.'})[x]+' Subtracting the two drops gives the same result, 7 − '+x+' = '+(7-x)+' points. This is difference-in-differences.'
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
const reflection={1:'Should each shop or each daily check get equal weight for the chain’s limit?',3:'How many stores can you afford, and what margin would that buy?',10:'What assumption could change your answer?'}
practice.lastElementChild.insertAdjacentHTML('beforebegin','<p><em>'+reflection[n]+'</em></p>')
})()
