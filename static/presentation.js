'use strict';
// The lesson DOM is the only content source. No separate slide manuscript.
(() => {
  // A bookmark is a lesson and a section only. Never persist answers or infer completion.
  const bookmarkKey='data-to-decisions.place.v1';
  const resume=document.querySelector('[data-start-course]');
  if(resume){
    const startHref=resume.getAttribute('href');
    const startLabel=resume.textContent;
    function restoreLink(){
      resume.setAttribute('href',startHref);
      resume.textContent=startLabel;
      try{
        const place=JSON.parse(localStorage.getItem(bookmarkKey));
        if(!place || typeof place.section!=='string' || !Number.isInteger(place.lesson) || place.lesson<1 || place.lesson>10 ||
           !/^[a-z][a-z0-9-]{0,65}$/.test(place.section))return;
        resume.setAttribute('href','lesson-'+place.lesson+'.html#'+place.section);
        const reading=place.section==='quick'||place.section.startsWith('quick-')?'short':'full';
        resume.textContent='Resume Lesson '+place.lesson+' ('+reading+') →';
      }catch{/* Private browsing can disable storage. Start Lesson 1 still works. */}
    }
    restoreLink();
    window.addEventListener('pageshow',restoreLink);
    window.addEventListener('storage',restoreLink);
  }
  const start = document.querySelector('[data-present-start]');
  if (!start) return;
  const pathway=document.querySelector('.study-path');
  const quick=document.getElementById('quick');
  function readingMode(id){
    if(!quick)return;
    const target=document.getElementById(id);
    const short=!target || id==='main' || quick.contains(target);
    quick.hidden=!short;
    quick.parentElement.classList.toggle('short-reading',short);
    if(id==='quick-practice')document.getElementById('quick-example').open=true;
    if(!short)document.querySelectorAll('.lesson-depth').forEach(d=>d.open=true);
  }
  if(quick){
    const box=document.getElementById('class-mode');
    box.parentElement.hidden=false;
    function prepare(){
      quick.querySelectorAll('details').forEach(d=>d.open=d.id==='quick-example'&&!box.checked);
    }
    try{box.checked=sessionStorage.getItem('course.classroom')==='yes';}catch{}
    prepare();
    box.addEventListener('change',()=>{
      prepare();
      try{sessionStorage.setItem('course.classroom',box.checked?'yes':'no');}catch{}
    });
    readingMode(location.hash.slice(1));
    quick.querySelector('a[href="#full-reading"]').addEventListener('click',e=>{
      if(!e.ctrlKey&&!e.metaKey&&!e.shiftKey&&!e.altKey)readingMode('full-reading');
    });
  }
  function revealSection(id){
    readingMode(id);
    const target=document.getElementById(id);
    const parent=target?.closest('details.lesson-depth');
    if(parent && parent!==target && !parent.open)parent.open=true;
    return target;
  }
  if(pathway){
    const lesson=document.querySelector('main.student-lesson');
    const depths=[...lesson.querySelectorAll('.lesson-depth')];
    const full=lesson.querySelector('[data-full-study]');
    function syncReading(){
      const expanded=depths.every(node=>node.open);
      full.textContent=quick||expanded?'Show short lesson':'Show full lesson';
      full.setAttribute('aria-expanded',String(expanded));
    }
    full.hidden=false;
    full.addEventListener('click',()=>{
      if(quick){
        readingMode('quick');
        location.hash='quick';
        quick.focus();
        return;
      }
      const expand=!depths.every(node=>node.open);
      depths.forEach(node=>{node.open=expand;});
      syncReading();
      const index=lesson.querySelector('.roadmap details');
      index.open=expand && matchMedia('(min-width:721px)').matches;
      if(!expand && location.hash && document.getElementById(location.hash.slice(1))?.closest('.lesson-depth')){
        history.replaceState(null,'',location.pathname+location.search+'#decision-brief');
      }
    });
    depths.forEach(node=>node.addEventListener('toggle',syncReading));
    syncReading();
    lesson.querySelectorAll('a[href^="#"]').forEach(link=>link.addEventListener('click',event=>{
      if(!event.ctrlKey&&!event.metaKey&&!event.shiftKey&&!event.altKey)revealSection(link.hash.slice(1));
    }));
    function fromHash(){
      const target=revealSection(location.hash.slice(1));
      if(quick && target)requestAnimationFrame(()=>target.scrollIntoView({block:'start'}));
    }
    fromHash();
    window.addEventListener('hashchange',fromHash);
    const stops=[...lesson.querySelectorAll('#decision-brief, .lesson-depth .lesson-step, #example, #practice, #independent-practice, #memo, #big-picture, #finish')];
    function rememberPlace(){
      if(document.documentElement.classList.contains('presenting') || document.body.classList.contains('printing-slides'))return;
      const edge=pathway.offsetHeight+Math.min(160,innerHeight*0.28);
      let section=quick&&!quick.hidden?'quick':'decision-brief';
      if(section==='quick' && document.getElementById('quick-example').open){
        for(const key of ['quick-example','quick-practice','quick-next']){
          if(document.getElementById(key).getBoundingClientRect().top<=edge)section=key;
        }
      }
      for(const node of stops){
        if(node.getClientRects().length && node.getBoundingClientRect().top<=edge)section=node.id;
      }
      // Returning to the header or centering a sticky link can scroll the last
      // selected section down the screen just before the page is hidden.
      const target=document.getElementById(location.hash.slice(1));
      if(stops.includes(target) && target.getClientRects().length){
        const rect=target.getBoundingClientRect();
        if(scrollY<2 || (rect.top<innerHeight*.72 && rect.bottom>edge))section=target.id;
      }
      if(scrollY+innerHeight>=document.documentElement.scrollHeight-4 && scrollY>0){
        section=quick && !quick.hidden?'quick-next':'finish';
      }
      try{localStorage.setItem(bookmarkKey,JSON.stringify({lesson:Number(lesson.dataset.number),section}));}
      catch{/* A bookmark is optional. */}
    }
    window.addEventListener('pagehide',rememberPlace);
    document.addEventListener('visibilitychange',()=>{if(document.hidden)rememberPlace();});
    let forPrint=[];
    window.addEventListener('beforeprint',()=>{
      if(document.body.classList.contains('printing-slides'))return;
      forPrint=depths.filter(node=>!node.open);
      forPrint.forEach(node=>{node.open=true;});
    });
    window.addEventListener('afterprint',()=>{forPrint.forEach(node=>{node.open=false;});forPrint=[];});
    const items=[...pathway.querySelectorAll('a[href^="#"]')];
    const sections=items.map(item=>document.getElementById(item.hash.slice(1)));
    let queued=false;
    function highlight(){
      queued=false;
      const boundary=pathway.offsetHeight+Math.min(160,innerHeight*0.28);
      let current=0;
      sections.forEach((section,i)=>{if(section.getBoundingClientRect().top<=boundary)current=i;});
      if(scrollY+innerHeight>=document.documentElement.scrollHeight-4)current=items.length-1;
      items.forEach((item,i)=>{
        if(i===current)item.setAttribute('aria-current','step');
        else item.removeAttribute('aria-current');
      });
    }
    function update(){if(!queued){queued=true;requestAnimationFrame(highlight);}}
    window.addEventListener('scroll',update,{passive:true});
    window.addEventListener('resize',update);
    window.addEventListener('pageshow',update);
    document.addEventListener('toggle',update,true);
    highlight();
    const quiz=document.getElementById('practice');
    const reset=quiz.querySelector('.reset-quiz');
    const solution=document.querySelector('[data-exercise-answer]');
    // A deliberate jump to Check reveals the result. Scrolling past it never does.
    function showSolution(){if(location.hash==='#check')solution.open=true;}
    window.addEventListener('hashchange',showSolution);
    showSolution();
    document.querySelectorAll('a[href="#check"]').forEach(link=>link.addEventListener('click',event=>{
      if(!event.ctrlKey&&!event.metaKey&&!event.shiftKey&&!event.altKey)solution.open=true;
    }));
    document.querySelector('[data-retry]').addEventListener('click',()=>{
      solution.open=false;
      document.querySelector('#independent-practice .hint').open=false;
    });
    reset.addEventListener('click',()=>{
      quiz.querySelectorAll('input').forEach(choice=>{choice.checked=false;});
      quiz.querySelectorAll('details').forEach(detail=>{detail.open=false;});
      quiz.querySelector('.reply').textContent='';
      reset.hidden=true;
      quiz.querySelector('input').focus();
    });
    quiz.addEventListener('change',event=>{
      const choice=event.target;
      if(!choice.matches('input[type=radio]'))return;
      reset.hidden=false;
      const reply=quiz.querySelector('.reply');
      const right=choice.dataset.correct==='1';
      reply.classList.toggle('correct',right);
      reply.textContent=(right?'Correct. ':'Try again. ')+choice.dataset.feedback;
    });
    window.addEventListener('pageshow',()=>{
      const selected=quiz.querySelector('input:checked');
      if(selected)selected.dispatchEvent(new Event('change',{bubbles:true}));
    });
  }
  const dialog = document.getElementById('lesson-presentation');
  const stage = dialog.querySelector('.slide-card');
  const body = dialog.querySelector('.slide-body');
  const title = dialog.querySelector('.slide-title');
  const phase = dialog.querySelector('.slide-phase');
  const counter = dialog.querySelector('.slide-counter');
  const chooser = dialog.querySelector('.slide-chooser');
  const notes = dialog.querySelector('.slide-notes');
  const notesButton = dialog.querySelector('[data-slide-notes]');
  const frames = [];
  // Use the next section's reading question before its slides reveal the answer.
  // The opening two frames already pose their own questions.
  const bridge = document.createElement('p');
  bridge.className='slide-transition';
  bridge.hidden=true;
  body.after(bridge);
  const lastLinks=dialog.querySelector('.deck-end');
  const nextButton=dialog.querySelector('[data-slide-next]');
  const appendix=dialog.dataset.route==='appendix';
  const clean = node => {
    const copy = node.cloneNode(true);
    copy.removeAttribute('id');
    copy.querySelectorAll('[id]').forEach(x => x.removeAttribute('id'));
    const disclosures=[...(copy.matches('details')?[copy]:[]),...copy.querySelectorAll('details')];
    disclosures.forEach(detail=>{
      detail.open=false;
      const answer=detail.querySelector(':scope > template[data-slide-answer]');
      if(answer)detail.replaceChildren(detail.querySelector('summary'),...answer.content.cloneNode(true).children);
    });
    copy.querySelectorAll('template').forEach(x=>x.remove());
    return copy;
  };
  function chunks(node) {
    if (node.matches('.table-scroll')) {
      const rows = [...node.querySelectorAll('tbody > tr')];
      const output = [];
      for (let i = 0; i < rows.length; i += 6) {
        const part = clean(node); const tb = part.querySelector('tbody'); tb.replaceChildren(...rows.slice(i,i+6).map(clean));
        if (rows.length > 6) part.querySelector('caption').append(` · rows ${i+1}–${Math.min(i+6,rows.length)}`);
        output.push(part);
      }
      return output.length ? output : [clean(node)];
    }
    if (node.matches('pre')) {
      const steps = [...node.querySelectorAll('code > [data-lab-step]')];
      if (steps.length) return steps.map(step=>{
        const pre=document.createElement('pre');
        const code=document.createElement('code');
        code.textContent=step.textContent.trimEnd();
        pre.append(code);
        pre.dataset.labNote=step.dataset.labNote;
        return pre;
      });
      const lines = node.textContent.trimEnd().split('\n'); const result=[];
      for(let i=0;i<lines.length;i+=10) {const p=document.createElement('pre');const code=document.createElement('code');code.textContent=lines.slice(i,i+10).join('\n');p.append(code);result.push(p);}
      return result;
    }
    return [clean(node)];
  }
  const linkOnly=node=>node.matches('p')&&node.children.length===1&&node.firstElementChild.matches('a');
  function prose(container){
    return [...container.children].flatMap(node=>{
      if(node.matches('p:not(.calculation):not(.lecture-phase)')&&!linkOnly(node))return [node.outerHTML];
      if(node.matches('.memo'))return [prose(node)];
      return [];
    }).join('');
  }
  function answerNotes(detail){
    const copy=detail.cloneNode(true);copy.querySelectorAll('template,summary').forEach(node=>node.remove());
    return copy.querySelector('p')?copy.innerHTML:'';
  }
  function addBlocks(nodes,heading,source,explanation='') {
    for(let i=0;i<nodes.length;i++){
      const node=nodes[i];
      if(node.matches('h2,h3,template,.memo,.downloads,.text-link,nav,p:not(.calculation)')||linkOnly(node))continue;
      if(node.matches('.teaching-block')){addBlocks([...node.querySelector('.teaching-visual').children],node.dataset.presentationTitle,source,node.querySelector('.teaching-explanation')?.innerHTML || explanation);continue;}
      if(node.matches('.check')){addContainer(node,node.querySelector('h3')?.textContent||heading,source);continue;}
      if(node.matches('ul,ol')&&nodes[i+1]?.matches('details')){
        const detail=nodes[++i];frames.push({title:heading,source,nodes:[clean(node),clean(detail)],notes:explanation+answerNotes(detail)});continue;
      }
      for(const part of chunks(node)){
        frames.push({title:heading,source,nodes:[part],notes:part.dataset.labNote || (explanation+(node.matches('details')?answerNotes(node):''))});
      }
    }
  }
  function addContainer(container,heading,source){
    const template=container.querySelector(':scope > template[data-slide-outline]');
    const explanation=prose(container);
    const detail=container.matches('.check')?container.querySelector(':scope > details'):null;
    if(template){
      const nodes=[...template.content.children].map(clean);
      if(detail)nodes.push(clean(detail));
      frames.push({title:heading,source,nodes,notes:explanation+(detail?answerNotes(detail):'')});
    }
    addBlocks([...container.children].filter(node=>node!==detail),heading,source,explanation);
  }
  const hero=document.querySelector('main .hero');
  const h1=hero.querySelector('h1');
  const intro=hero.querySelector(':scope > template[data-slide-outline]');
  function titleFrames(container,build){
    const first=frames.length;
    if(first && container.matches('[data-present-source]')){
      frames[first-1].nextQuestion=container.querySelector('h2').textContent;
    }
    build();
    // The appendix keeps its solution outside the slide so readers can reveal it separately.
    if(container.id==='extension' && frames[first]){
      const solution=document.querySelector('details[data-extension-answer]');
      if(solution)frames[first].notes='<h4>Worked decision</h4>'+answerNotes(solution)+'<h4>Full exercise</h4>'+frames[first].notes;
    }
    // Keep the exercise data on screen with the first two questions.
    // The same worked answers used in self-study belong in presenter notes.
    if(container.id==='independent-practice'){
      const inputs=container.querySelector('.exercise-input');
      if(inputs && frames[first])frames[first].nodes.unshift(clean(inputs));
      const answers=document.querySelectorAll('[data-exercise-answer] .solution-copy > ol > li');
      if(answers.length===3 && frames.length-first===2){
        frames[first].notes=answers[0].innerHTML+answers[1].innerHTML;
        frames[first+1].notes=answers[2].innerHTML;
      }
    }
    const titles=JSON.parse(container.dataset.slideTitles);
    if(titles.length!==frames.length-first)throw new Error('Slide title count differs from content: '+container.id);
    titles.forEach((text,i)=>{frames[first+i].title=text;frames[first+i].phase=container.dataset.teachingPhase||'Technical continuation';});
  }
  titleFrames(hero,()=>frames.push({title:h1.textContent,source:'main',nodes:[...intro.content.children].map(clean),notes:prose(hero)+(hero.querySelector(".opening-note")?.innerHTML || "")}));
  const brief=document.querySelector('.brief');
  if(brief)titleFrames(brief,()=>addContainer(brief,'The decision brief','decision-brief'));
  document.querySelectorAll('[data-present-source]').forEach(section=>titleFrames(section,()=>addContainer(section,section.querySelector('h2').textContent,section.id)));
  frames.forEach((frame,i)=>{const option=document.createElement('option');option.value=String(i);option.textContent=`${i+1}. ${frame.title}`;chooser.append(option);});
  let index=0;let showNotes=false;let closing=false;let ownsFullscreen=false;
  function fit(){
    // Keep the prompt in reading order on small screens, without squeezing a long slide.
    if(!bridge.hidden){
      if(innerWidth<=800 || innerHeight<600)body.append(bridge);
      else body.after(bridge);
    }
    body.style.fontSize='';
    body.classList.remove('compact-table');
    body.querySelectorAll('figure').forEach(figure=>{
      const svg=figure.querySelector('svg');
      if(svg){
        const extra=body.contains(bridge)?bridge.offsetHeight+16:0;
        const other=figure.getBoundingClientRect().height-svg.getBoundingClientRect().height+extra;
        const style=getComputedStyle(body);
        svg.style.maxHeight=`${Math.max(100,body.clientHeight-other-parseFloat(style.paddingTop)-parseFloat(style.paddingBottom)-4)}px`;
      }
    });
    if(window.innerWidth<700){
      dialog.querySelector('.slide-scroll-hint').hidden=body.scrollHeight<=body.clientHeight+2;
      return;
    }
    const base=parseFloat(getComputedStyle(body).fontSize);
    for(let size=base;size>=22;size-=1){body.style.fontSize=`${size}px`;if(body.scrollHeight<=body.clientHeight+2 && body.scrollWidth<=body.clientWidth+2)break;}
    if(body.scrollHeight>body.clientHeight+2 && body.querySelector('table'))body.classList.add('compact-table');
    dialog.querySelector('.slide-scroll-hint').hidden=body.scrollHeight<=body.clientHeight+2 && body.scrollWidth<=body.clientWidth+2;
  }
  function address(){const u=new URL(location.href);u.searchParams.set('present','1');u.searchParams.set('slide',String(index+1));history.replaceState(null,'',u);}
  function render(next){
    index=Math.max(0,Math.min(frames.length-1,next));const frame=frames[index];title.textContent=frame.title;phase.textContent=frame.phase;body.replaceChildren(...frame.nodes.map(clean));
    bridge.hidden=!frame.nextQuestion;
    bridge.textContent=frame.nextQuestion||'';
    body.scrollTop=0;notes.innerHTML='<h3>Teaching notes</h3>'+frame.notes;notes.scrollTop=0;
    notes.hidden=!showNotes;notesButton.setAttribute('aria-pressed',String(showNotes));chooser.value=String(index);
    counter.textContent=`${index+1} / ${frames.length}`;stage.dataset.slide=String(index+1);stage.dataset.source=frame.source;
    dialog.querySelector('[data-slide-prev]').disabled=index===0;
    const last=index===frames.length-1;
    lastLinks.hidden=!last;
    nextButton.classList.toggle('at-end',last);
    nextButton.textContent=last?(appendix?'Back to lesson →':'Practise Lesson '+dialog.dataset.lesson+' →'):'Next →';
    address();fit();
  }
  function open(){if(!dialog.open)dialog.showModal();document.documentElement.classList.add('presenting');render(index);stage.focus();}
  function close(destination){
    if(closing)return;closing=true;
    if(ownsFullscreen && document.fullscreenElement===document.documentElement)document.exitFullscreen().catch(()=>{});
    dialog.close();document.documentElement.classList.remove('presenting');
    const u=new URL(location.href);u.searchParams.delete('present');u.searchParams.delete('slide');const id=typeof destination==='string'?destination:frames[index].source;
    u.hash=id;history.replaceState(null,'',u);
    const source=revealSection(id);
    if(source){
      source.tabIndex=-1;
      source.focus({preventScroll:true});
      source.scrollIntoView({block:'start',behavior:'instant'});
    }
    closing=false;
  }
  start.hidden=false;start.addEventListener('click',open);
  nextButton.addEventListener('click',()=>{
    if(index<frames.length-1)render(index+1);
    else if(appendix)location.assign('lesson-'+dialog.dataset.lesson+'.html#calculate');
    else close('practice');
  });
  dialog.querySelector('[data-slide-prev]').addEventListener('click',()=>render(index-1));
  chooser.addEventListener('change',()=>render(Number(chooser.value)));
  dialog.querySelector('[data-slide-close]').addEventListener('click',close);
  dialog.querySelector('[data-slide-read]').addEventListener('click',close);
  notesButton.addEventListener('click',()=>{showNotes=!showNotes;notes.hidden=!showNotes;notesButton.setAttribute('aria-pressed',String(showNotes));fit();});
  dialog.querySelector('[data-slide-fullscreen]').addEventListener('click',async()=>{
    try{
      if(ownsFullscreen && document.fullscreenElement===document.documentElement)await document.exitFullscreen();
      else{await document.documentElement.requestFullscreen();ownsFullscreen=true;}
      dialog.querySelector('.slide-status').textContent='';
    }
    catch{dialog.querySelector('.slide-status').textContent='Full screen is unavailable here; presentation mode remains active.';}
  });
  document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement)ownsFullscreen=false;requestAnimationFrame(fit);});
  dialog.addEventListener('cancel',event=>{event.preventDefault();close();});
  document.addEventListener('keydown',event=>{
    if(!dialog.open || event.ctrlKey || event.altKey || event.metaKey || event.target.matches('select,input,textarea'))return;
    if(['ArrowRight','PageDown'].includes(event.key)||(event.key===' '&&!event.target.closest('button,summary,a'))){event.preventDefault();render(index+1);}
    if(['ArrowLeft','PageUp'].includes(event.key)){event.preventDefault();render(index-1);}
    if(event.key==='Home'){event.preventDefault();render(0);}if(event.key==='End'){event.preventDefault();render(frames.length-1);}
  });
  window.addEventListener('resize',()=>{if(dialog.open)requestAnimationFrame(fit);});
  dialog.querySelector('[data-slide-print]').addEventListener('click',()=>{
    document.getElementById('printed-slides')?.remove();const deck=document.createElement('div');deck.id='printed-slides';
    frames.forEach((frame,i)=>{const page=document.createElement('section');const label=document.createElement('p');label.className='print-slide-label';label.textContent=`${h1.textContent} · ${i+1}/${frames.length}`;const heading=document.createElement('h2');heading.textContent=frame.title;page.append(label,heading,...frame.nodes.map(clean));deck.append(page);});
    document.body.append(deck);document.body.classList.add('printing-slides');window.print();
  });
  window.addEventListener('afterprint',()=>{document.body.classList.remove('printing-slides');document.getElementById('printed-slides')?.remove();});
  const params=new URLSearchParams(location.search);
  if(params.get('present')==='1'){index=Math.max(0,Math.min(frames.length-1,(parseInt(params.get('slide'),10)||1)-1));open();}
})();
