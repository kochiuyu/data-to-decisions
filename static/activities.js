(() => {
  const quick = document.getElementById('quick')
  const n = Number(quick.closest('main').dataset.number)
  const activities = {
    2: ['Staff checked the shelf once after each delivery. Of 50 deliveries, 20 were late. Four of those 20 were followed by an empty shelf. Which group fits your question?', 'Count from', ['All 50', '20 late'], 0],
    4: ['A line fitted to past records starts at 6% for same-day delivery. Its slope is 2 percentage points per extra day. For which wait would 10% exceed the forecast?', 'Days waiting', [1,2,3], 0],
    5: ['Compare shops with similar demand and promotions. From a two-day wait, each extra day adds 1.5 percentage points to the forecast outside the city. The city rise is 0.3 points larger. How far apart will the forecasts be?', 'Extra days', [0,1,2], 1],
    6: ['Replay a week neither forecast has seen. Each picks two shops using only Monday morning’s information. Count the days each pick had shortages over seven days. Would a better list score higher or lower?', 'Reveal records', ['List A','List B','Both'], 2],
    7: ['The average empty-shelf rate was 14% without an offer, 11% for all shops offered reminders and 9% for users alone. Which group should you compare with the no-offer shops?', 'Compare with', ['All 20 offered','12 users only'], 0],
    8: ['Long waits can encourage sign-up and leave shelves empty. Alerts can help by prompting earlier orders. To estimate the total effect, which difference should we hold fixed?', 'Match shops on', ['Nothing','Prior wait','Order timing after sign-up'], 0],
    9: ['B reports a 12% empty-shelf rate and C reports 9%. If B corrects its rate to 15%, will the average rise by one, two or three percentage points?', 'B’s reported rate', ['9%','12%','15%'], 1]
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
      explanation = i ? 'Use 20% for a late delivery. Set aside the 30 on-time deliveries. All four cases remain, but now they are four out of 20. Risk within a specified group is called conditional probability.' : 'The 8% answers a question you could ask before knowing the delivery time. How often was a delivery both late and followed by an empty shelf? Yours is already late. Which 30 deliveries can you set aside?'
    }
    if (n===4) {
      const days=i+1, predicted=6+2*days
      chart=bar('Expected · 6 + 2 × '+days,predicted,15)+bar('Observed',10,15,'%',true)
      explanation='Subtract the forecast from the observed rate. This gap is the residual. Here 10% − '+predicted+'% = '+['+2 percentage points. Check this shop first. It had more shortages than expected.','0 percentage points. The forecast and observation coincide, so the two dots overlap.','−2 percentage points. A longer wait raised the forecast above the observed rate.'][i]
    }
    if (n===5) {
      chart=bar('Outside · 10 + 1.5 × '+i,10+1.5*i,15)+bar('City · 10 + 1.8 × '+i,+(10+1.8*i).toFixed(1),15,'%',true)
      explanation=['Both start at 10%. The city rise is 1.5 + 0.3 = 1.8 percentage points per extra day. Will the shops stay tied?', 'The city rise is 1.5 + 0.3 = 1.8 percentage points. The forecasts are now 11.8% − 11.5% = 0.3 points apart.', 'The city forecast rises by 1.5 + 0.3 = 1.8 points per day. After two extra days, the gap is 13.6% − 13% = 0.6 points.'][i]+' When the slope depends on location, we call it an interaction. Here the gap grows by 0.3 points per extra day.'
    }
    if (n===6) {
      if(i!==1) chart+=bar('A · 7 + 5',12,14,' shop-days')
      if(i!==0) chart+=bar('B · 6 + 3',9,14,' shop-days',true)
      explanation=i===2?'Higher is better for targeting. With two picks each, A found 12 − 9 = 3 more shop-days of shortage than B. How big a lead would B need in week 2 to win overall?':'Each number counts days with shortages at one pick. Two shops × seven days gives a maximum of 14 shop-days. Choose “Both” to compare.'
    }
    if (n===7) {
      chart=bar('No offer',14,20)+bar(i?'Users only':'All offered',i?9:11,20,'%',true)
      explanation=i?'The observed gap is 14% − 9% = 5 percentage points. But managers chose whether to act. Those who acted may already have managed stock better. Who did the lottery select?':'Keep all 20, including the eight who ignored the offer. The lottery assigned offers. The estimated reduction is 14% − 11% = 3 percentage points. This includes the level of use you got for your money.'
    }
    if (n===8) {
      explanation=['Even if alerts did nothing, shops with longer waits could run out more often. If those shops sign up more often too, a simple comparison could make alerts look harmful. Which factor drives both outcomes?', 'Compare shops with and without alerts that faced similar waits before sign-up. This accounts for one common cause of sign-up and shortages. Check whether past demand also differs before deciding to cancel.', 'Suppose an alert moves an order from Wednesday to Monday. Comparing only shops that ordered on Wednesday could hide this benefit. Order timing is part of how alerts may work. Which difference was already there before sign-up?'][i]
    }
    if (n===9) {
      const b=9+3*i
      chart=bar('B · two matches',b,15)+bar('C · one match',9,15,'%',true)
      explanation='('+b+'% + '+b+'% + 9%) ÷ 3 = '+(2*b+9)/3+'%. '+['Both shops now report 9%. B fell by 3 percentage points from 12%, so the average fell by 2 points from 11%.','Each alert shop gets one comparison. Two of the three use B, so a correction to B changes two entries. Try 15%.','B rose by 3 percentage points. Two of three entries rose, so the average rose by (2 ÷ 3) × 3 = 2 points from 11%.'][i]+' Reusing B gives it more weight. Only two distinct shops supply the records.'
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
  if(n===9) result.innerHTML='<p>Make a prediction. Start at 12%, then try a correction in either direction.</p>'
  else result.innerHTML='<p>Make a prediction, then choose a setting to check it.</p>'
  example.replaceChildren(example.querySelector('summary'),heading,region,practice)
  practice.lastElementChild.insertAdjacentHTML('beforebegin','<p><em>Which fact supports your decision?</em></p>')
})()
