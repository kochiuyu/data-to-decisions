// Each diagram uses the current selection. Text equivalents stay in the result.
function illustrate(n, v) {
  const green='#14644e', rust='#a3461f', ink='#234239'
  const line=(a,b,c,d,color=ink,dash='')=>'<line x1="'+a+'" y1="'+b+'" x2="'+c+'" y2="'+d+'" stroke="'+color+'" stroke-width="2.5" stroke-dasharray="'+dash+'"/>'
  const dot=(x,y,color=green)=>'<circle cx="'+x+'" cy="'+y+'" r="4" fill="'+color+'"/>'
  const tag=(x,y,label,color=ink)=>'<text x="'+x+'" y="'+y+'" fill="'+color+'" text-anchor="middle">'+label+'</text>'
  const svg=(h,s)=>'<svg class="sketch" viewBox="0 0 304 '+h+'" aria-hidden="true">'+s+'</svg>'
  const strip=items=>'<div class="sequence" aria-hidden="true">'+items.map(t=>'<span>'+t+'</span>').join('')+'</div>'
  if(n===2){
    let s=''
    for(let j=0;j<50;j++)s+=dot(14+14*(j%10),11+14*Math.floor(j/10),j<4?rust:j<20?green:v?'#dbe3df':'#82948d')
    return svg(80,s+tag(226,15,'20 late')+tag(226,33,'4 of 20 empty',rust)+tag(226,62,v?'30 set aside':'30 on time'))
  }
  if(n===3){
    const m=10/Math.sqrt(v), means=[-0.7,0,1.15,0.3].map(z=>12+z*m)
    let s=line(152,8,152,96,ink,'3 4')+tag(152,112,'12% true mean')
    ;means.forEach((avg,j)=>{
      const x=152+31*(avg-12),y=14+j*24,c=Math.abs(avg-12)>m?rust:green
      s+=line(x-31*m,y,x+31*m,y,c)+dot(x,y,c)
    })
    return '<details><summary>What if we repeated the audit?</summary>'+svg(120,s)+'<p>Imagine the true mean is 12%. Four illustrative audits give '+means.map(x=>x.toFixed(1)+'%').join(', ')+'. Centre a range on each estimate using the selected margin. '+means.filter(a=>Math.abs(a-12)<=m).length+' of these four ranges cross 12%. These examples deliberately include a miss. With a 95% method, about 95 in 100 ranges would cover the true mean over many random audits under the assumptions.</p></details>'
  }
  if(n===4){
    const x=34+76*v,y=111-23*v
    return svg(140,line(34,111,262,42,green)+line(x,y,x,65,rust,'4 2')+dot(x,y)+dot(x,65,rust)+tag(94,20,'Expected',green)+tag(214,20,'Actual 10%',rust)+[0,1,2,3].map(i=>tag(34+76*i,133,i+'d')).join(''))
  }
  if(n===5){
    const x=32+103*v
    return svg(154,line(32,125,238,17,rust)+line(32,125,238,35,green)+dot(x,125-54*v,rust)+dot(x,125-45*v)+tag(270,17,'City',rust)+tag(270,47,'Outside',green)+tag(36,105,'10%')+[0,1,2].map(i=>tag(32+103*i,148,'+'+i+'d')).join(''))
  }
  if(n===6)return strip(['1 · Fit<br>Past weeks','2 · Choose<br>Later weeks','3 · Test<br>Unseen weeks'])+'<p>Train each forecast on past weeks. Choose settings on later weeks (validation). Keep the final weeks out of both steps so you can test the chosen forecast on new data.</p>'
  if(n===7)return strip(v?['12 used','8 excluded']:['12 used','8 ignored','20 offered'])
  if(n===8)return '<div class="paths"><div class="'+(v===1?'chosen':'')+'">Sign-up ← Long wait → Shortage</div><div class="'+(v===2?'chosen':'')+'">Alert → Earlier order → Fewer shortages</div></div>'
  if(n===9)return strip(['1 → B<br>'+v+'%','2 → B<br>'+v+'%','3 → C<br>9%'])
  if(n===10){
    const y=24+12*v
    return svg(153,tag(48,16,'18%')+line(48,24,184,108,green)+line(48,24,184,y,rust,'6 4')+dot(48,24)+dot(184,108)+tag(237,128,'11% actual',green)+tag(235,y-8,(18-v)+'% if no alerts',rust)+tag(48,148,'Before')+tag(184,148,'After'))
  }
  return ''
}
