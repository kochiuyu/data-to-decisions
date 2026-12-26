(() => {
  const quick = document.getElementById('quick')
  const n = Number(quick.closest('main').dataset.number)
  const activities = {
    2: ['Of 50 deliveries, 20 were late. Four of those 20 left shelves empty. Which group measures risk once a delivery is late?', 'Count from', ['All 50', '20 late'], 0],
    4: ['Past records suggest 6% for same-day delivery, plus 2 percentage points per day. Which wait makes 10% look high?', 'Days waiting', [1,2,3], 0],
    5: ['From 10% in both shops, each extra day outside the city adds 1.5 percentage points. In the city it adds 1.8. How does the gap grow?', 'Extra days', [0,1,2], 1],
    6: ['Use a week neither forecast trained on. Each picks two shops using only Monday morning’s information. Which list spotted more shop-days of shortages in week 1?', 'Reveal records', ['List A','List B','Both'], 2],
    7: ['Shops without an offer averaged 14% empty shelves. All offered shops averaged 11%, users alone 9%. Which comparison is fair?', 'Compare with', ['All 20 offered','12 users only'], 0],
    8: ['Slow deliveries encourage sign-up. Alerts may prompt earlier orders. Which difference should we hold fixed?', 'Match shops on', ['Nothing','Prior wait','Later orders'], 0],
    9: ['C reports 9% empty shelves. B reports 12%. If B corrects its figure, how much does the comparison average change?', 'B’s reported rate', ['9%','12%','15%'], 1]
  }
  const [question, label, options] = activities[n]
  const example = quick.querySelector('#quick-example')
  const practice = quick.querySelector('#quick-practice')
  const heading = document.createElement('h3')
  heading.textContent = question
  const region = document.createElement('aside')
  region.className = 'experiment'
  region.innerHTML = '<div id="pick" class="pick" role="group" aria-labelledby="pick-label"><span id="pick-label">'+label+'</span><div class="pair"></div></div><div id="result" role="status" aria-atomic="true"></div>'
  const group = region.querySelector('.pair')
  const result = region.querySelector('#result')
  function bar(name, value, max, unit='%', alternate=false) {
    return '<div class="line"><span>'+name+'</span><b>'+value+unit+'</b></div><div class="track"><i style="width:'+(100*value/max)+'%;background:'+(alternate?'#a65325':'#196751')+'"></i></div>'
  }
  function show(i) {
    Array.from(group.children).forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)))
    let chart='', explanation=''
    if (n===2) {
      const count = i ? 20 : 50
      chart = bar('4 ÷ '+count,400/count,100)
      explanation = i ? 'Once you know the delivery is late, set aside the 30 on-time deliveries. Shelves were empty after four of the 20 late deliveries. This conditional probability describes risk. A busy weekend could explain both delays and shortages.' : 'The 8% counts both events together across all deliveries. If yours is already late, should the 30 on-time deliveries still count?'
    }
    if (n===4) {
      const days=i+1, predicted=6+2*days
      chart=bar('Expected · 6 + 2 × '+days,predicted,15)+bar('Observed',10,15,'%',true)
      explanation='The gap, called a residual, is 10% − '+predicted+'% = '+['+2 points. Check why shortages exceeded the forecast.','0 points. This shop matches the prediction.','−2 points. This shop did better than expected.'][i]+' The gap alone can’t tell us why.'
    }
    if (n===5) {
      chart=bar('Outside · 10 + 1.5 × '+i,10+1.5*i,15)+bar('City · 10 + 1.8 × '+i,+(10+1.8*i).toFixed(1),15,'%',true)
      explanation=['Both start at 10%. Would you expect them to stay tied?','The city forecast rises 1.8 − 1.5 = 0.3 points more per day. That difference in slopes is an interaction.','After two extra days, the gap doubles to 2 × 0.3 = 0.6 points. The starting rates were identical.'][i]
    }
    if (n===6) {
      if(i!==1) chart+=bar('A · 7 + 5',12,14,' shop-days')
      if(i!==0) chart+=bar('B · 6 + 3',9,14,' shop-days',true)
      explanation=i===2?'A identified three more shop-days of shortages with two picks per list. Will its lead last?':'Two shops can account for up to 14 shop-days in a week. Choose “Both” to compare the lists.'
    }
    if (n===7) {
      chart=bar('No offer',14,20)+bar(i?'Users only':'All offered',i?9:11,20,'%',true)
      explanation=i?'The observed gap is 14% − 9% = 5 points. But managers chose whether to act. Those who acted may already have managed stock better. Who did the lottery select?':'Keep all 20, including the eight who ignored the offer. The lottery assigned offers, so 14% − 11% = 3 points estimates the reduction from offering reminders.'
    }
    if (n===8) {
      chart=['','<p>Compare shops with similar delivery times before sign-up.</p>',''][i]
      explanation=['A long wait before sign-up could make a manager seek alerts and leave shelves empty. That could make alerts look harmful. Which difference existed before sign-up?','Matching on earlier delivery times addresses one shared cause. Check whether other differences, such as past demand, still make the groups hard to compare.','If alerts prompt earlier orders, comparing only shops that ordered at the same time could hide the benefit you want to measure.'][i]
    }
    if (n===9) {
      const b=9+3*i
      chart=bar('B · two matches',b,15)+bar('C · one match',9,15,'%',true)
      explanation='('+b+' + '+b+' + 9) ÷ 3 = '+(2*b+9)/3+'%. Give each alert shop one comparison. B counts twice, so changing B by 3 points moves the average by 2. Only two distinct shops supply the evidence.'
    }
    result.innerHTML=illustrate(n,n===4?i+1:n===9?9+3*i:i)+chart+'<p class="result">'+explanation+'</p>'
  }
  options.forEach((value,i)=>{
    const b=document.createElement('button')
    b.type='button'; b.setAttribute('aria-pressed','false')
    b.textContent=value
    b.addEventListener('click',()=>show(i))
    group.append(b)
  })
  if(n===9) result.innerHTML='<p>Predict how much a three-point correction at B will move the average. Start at 12%, then try 15%.</p>'
  else result.innerHTML='<p>Make a prediction, then choose a setting to check it.</p>'
  example.replaceChildren(example.querySelector('summary'),heading,region,practice)
  practice.lastElementChild.insertAdjacentHTML('beforebegin','<p><em>Which fact supports your decision?</em></p>')
})()
