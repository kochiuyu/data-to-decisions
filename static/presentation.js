'use strict';
// The lesson DOM is the only content source. No separate slide manuscript.
(() => {
  // A bookmark is a lesson and a section only. Never persist answers or infer completion.
  const bookmarkKey='data-to-decisions.place.v1';
  // A file preview may allow the slideshow but forbid changing the address.
  // Keep slide fitting, focus and the return to the reading independent of it.
  function replaceAddress(url){
    try{
      if(typeof history.replaceState==='function')history.replaceState(null,'',url);
    }catch(error){
      if(error.name!=='SecurityError')throw error;
    }
  }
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
  // Begin shared figure choices
  function markLine(listing, number){
    let active;
    listing.querySelectorAll('.py-line,.project-line').forEach(line=>{
      const selected=line.dataset.n===number;
      line.classList.toggle('linked-line',selected);
      if(selected)active=line;
    });
    return active;
  }
  function traceLine(figure, button){
    const number=button.dataset.sourceLine;
    const step=number && figure.closest('.py-inner');
    if(!step)return;
    // Use the exact original statement, including indentation. The optional
    // alternatives in the picture never rewrite what a student will copy.
    const whole=step.querySelector(':scope > .py-whole');
    const source=whole && markLine(whole,number);
    const reading=figure.querySelector('.art-lesson');
    if(!source || !reading)return;
    const section=[...step.querySelectorAll(':scope > dl > .py-explain')]
      .find(x=>+x.dataset.start<=+number && +x.dataset.stop>=+number);
    const label=section?.querySelector('dt')?.cloneNode(true);
    label?.querySelector('span')?.remove();
    const title=document.createElement('strong');
    title.textContent='Original line '+number+(label?' · '+label.textContent.trim():'');
    const pre=document.createElement('pre');
    pre.className='py-fragment';
    const code=document.createElement('code');
    code.append(...source.cloneNode(true).childNodes);
    pre.append(code);
    const cue=reading.querySelector('.line-cue')||document.createElement('div');
    cue.className='line-cue';
    cue.replaceChildren(title,pre);
    if(!cue.parentElement)reading.querySelector('p:nth-of-type(2)').after(cue);
  }
  function showChoice(figure, button){
    const id=button.dataset.choice;
    const svg=figure.querySelector('svg');
    svg.querySelectorAll('[data-scene]').forEach(layer=>{
      layer.style.display=layer.dataset.scene===id?'':'none';
    });
    svg.setAttribute('aria-label',button.dataset.description);
    figure.querySelector('.case-result').textContent=button.dataset.caption;
    figure.querySelectorAll('.case-choices button').forEach(b=>{
      b.setAttribute('aria-pressed',String(b===button));
    });
    traceLine(figure,button);
  }
  function prepareChoices(scope, selected, changed){
    if(!scope)return;
    scope.querySelectorAll('.case-choices').forEach(group=>{
      const figure=group.closest('figure');
      const buttons=Array.from(group.querySelectorAll('button[data-choice]'));
      const requested=buttons.find(b=>b.dataset.choice===selected) || (changed&&buttons[0]);
      if(requested)showChoice(figure,requested);
      else if(buttons.length)traceLine(figure,buttons[0]);
      group.addEventListener('click',e=>{
        const target=e.target.closest('button[data-choice]');
        if(!target||target.getAttribute('aria-pressed')==='true')return;
        showChoice(figure,target);
        if(changed)changed(target.dataset.choice);
      });
      group.hidden=false;
    });
  }
  // End shared figure choices
  prepareChoices(document.querySelector('main'));
  const pathway=document.querySelector('.study-path');
  const quick=document.getElementById('quick');
  // Opening a guide link revisits a specific cell without creating a slide.
  if(document.getElementById('python')){
    const showStep=()=>{
      const step=document.getElementById(location.hash.slice(1));
      if(!step?.matches('details.py-step,details.py-hand,details.py-split,details.py-try,.py-picture,#python-shared,#extension-python'))return;
      if(step.matches('.py-hand,.py-split,.py-picture'))step.closest('.py-step').open=true;
      if(step.matches('details'))step.open=true;
      requestAnimationFrame(()=>step.scrollIntoView({block:'start'}));
    };
    window.addEventListener('hashchange',showStep);
    document.querySelectorAll('.py-guide a[href^="#python-"]').forEach(a=>{
      a.addEventListener('click',()=>{if(a.hash===location.hash)showStep()});
    });
    showStep();
  }
  function readingMode(id){
    if(!quick)return;
    const target=document.getElementById(id);
    const short=!target || id==='main' || quick.contains(target);
    quick.hidden=!short;
    quick.parentElement.classList.toggle('short-reading',short);
    document.querySelectorAll('main .teaching-visual > figure.visual-case').forEach(f=>{
      f.classList.toggle('arrived',f===target);
    });
    if(id==='quick-practice')document.getElementById('quick-example').open=true;
    if(id==='quick-notes')target.open=true;
    if(!short)document.querySelectorAll('.lesson-depth').forEach(d=>d.open=true);
  }
  if(quick){
    const box=document.getElementById('class-mode');
    const feedback=quick.querySelector('#result');
    const invitation=feedback?.innerHTML;
    box.parentElement.hidden=false;
    function prepare(){
      quick.querySelectorAll('details').forEach(d=>d.open=d.id==='quick-example'&&!box.checked);
    }
    try{box.checked=sessionStorage.getItem('course.classroom')==='yes';}catch{}
    prepare();
    box.addEventListener('change',()=>{
      // A projected lesson should start with a prediction, even after rehearsal.
      if(box.checked && feedback){
        feedback.innerHTML=invitation;
        quick.querySelectorAll('#pick button').forEach(b=>b.setAttribute('aria-pressed','false'));
      }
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
    if(target?.matches('details.recall'))target.open=true;
    if(target?.matches('details.practice-cell')){
      target.closest('details.figure-reading').open=true;
      target.open=true;
    }
    if(target?.matches('.py-context'))target.querySelector('details').open=true;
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
        replaceAddress(location.pathname+location.search+'#decision-brief');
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
    const figures=[...lesson.querySelectorAll('figure.visual-case[id]')];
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
      // Resume at the diagram being read, even in a long section. Remember
      // the cell if it fills the screen, without persisting answers or choices.
      for(const figure of figures){
        if(!figure.getClientRects().length)continue;
        const rect=figure.getBoundingClientRect();
        if(rect.top>edge||rect.bottom<=edge)continue;
        section=figure.id;
        const cell=figure.querySelector('details.practice-cell[open]');
        if(cell && cell.getClientRects().length){
          const r=cell.getBoundingClientRect();
          if(r.top<=edge && r.bottom>edge)section=cell.id;
        }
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
  // One frame can show either the picture or its original source material.
  // Other slides have exactly the same controls and numbering as before.
  const viewButton=document.createElement('button');
  viewButton.type='button';
  viewButton.className='slide-view';
  viewButton.hidden=true;
  body.id='presentation-content';
  viewButton.setAttribute('aria-controls',body.id);
  const viewMessage=document.createElement('span');
  viewMessage.className='slide-view-message';
  viewMessage.setAttribute('role','status');
  counter.after(viewButton,viewMessage);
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
    copy.querySelectorAll('.figure-tools,.art-pan-hint,.copy-python,.case-prompt,.case-context,.case-back').forEach(x=>x.remove());
    if(copy.matches('figure.visual-case')){
      copy.classList.remove('arrived');
      copy.removeAttribute('tabindex');
    }
    copy.querySelectorAll('.art-canvas').forEach(x=>x.replaceWith(x.querySelector('svg')));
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
  // Wrap long argument lists before breaking an identifier. A wbr creates
  // no spaces or newlines in the code that a student selects and copies.
  function codeListing(source,firstLine){
    const code=document.createElement('code');
    if(firstLine){
      // Line numbers are outside the code text. A wrapped expression keeps
      // one number, and selecting the cell still yields the original Python.
      source.split('\n').forEach((text,i)=>{
        const span=document.createElement('span');
        span.className='project-line';
        span.dataset.n=String(firstLine+i);
        span.append(...codeListing(text).childNodes);
        if(i)code.append('\n');
        code.append(span);
      });
      return code;
    }
    let start=0;
    for(let i=1;i<source.length;i++){
      const first=source[i-1],next=source[i];
      const comma=first===','&&/\S/.test(next);
      const access=/[\w)\]]/.test(first)&&(next==='['||(next==='.'&&/[a-z_]/i.test(source[i+1]||'')));
      if(!comma&&!access)continue;
      code.append(source.slice(start,i),document.createElement('wbr'));
      start=i;
    }
    code.append(source.slice(start));
    return code;
  }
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
        const number=step.dataset.labStep;
        const illustration=document.getElementById('python-visual-'+number);
        const source=step.textContent.trimEnd();
        const offset=illustration?source.split('\n').findIndex(line=>line.trim()===illustration.dataset.codeLine):-1;
        const first=offset<0?0:Number(illustration.dataset.anchorLine)-offset;
        if(first>0){
          pre.className='linked-listing';
          pre.dataset.workedStep=number;
        }
        pre.append(codeListing(source,first));
        pre.dataset.labNote=step.dataset.labNote;
        if(step.hasAttribute('data-complete-cell')){
          const probe=document.querySelector('#python-'+number+' .py-probe')?.cloneNode(true);
          if(probe){
            probe.querySelectorAll('h4,.copy-python').forEach(node=>node.remove());
            pre.dataset.labNote+='<details class="note-guide lab-check"><summary>Run a check with the class</summary>'+
              probe.innerHTML+'<p><a data-lab-detail href="#python-'+number+'">Leave slides and read step '+number+'</a></p></details>';
          }
        }
        return pre;
      });
      const lines = node.textContent.trimEnd().split('\n'); const result=[];
      for(let i=0;i<lines.length;i+=10){
        const p=document.createElement('pre');
        p.append(codeListing(lines.slice(i,i+10).join('\n')));
        result.push(p);
      }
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
      if(node.matches('h2,h3,template,.memo,.downloads,.text-link,.recall,nav,p:not(.calculation)')||linkOnly(node))continue;
      if(node.matches('.teaching-block')){
        let notes=node.querySelector('.teaching-explanation')?.innerHTML || explanation;
        const check=node.querySelector('.py-context .py-probe');
        if(check){
          const before=node.querySelector('.py-before');
          notes=(before?.outerHTML || '')+notes+'<details class="note-guide reading-check"><summary>Check the code with the class</summary>'+check.innerHTML+'</details>';
        }
        addBlocks([...node.querySelector('.teaching-visual').children],node.dataset.presentationTitle,source,notes);
        continue;
      }
      if(node.matches('.check')){addContainer(node,node.querySelector('h3')?.textContent||heading,source);continue;}
      if(node.matches('ul,ol')&&nodes[i+1]?.matches('details')){
        const detail=nodes[++i];frames.push({title:heading,source,nodes:[clean(node),clean(detail)],notes:explanation+answerNotes(detail)});continue;
      }
      for(const part of chunks(node)){
        // Python figures are alternative views of the relevant code fragment.
        // Code is the opening view. The handout follows the teacher's choice.
        const codePicture=part.dataset.workedStep?document.getElementById('python-visual-'+part.dataset.workedStep):null;
        const visual=codePicture||node;
        // Keep the extra practice cell off the projected notes. It includes
        // a download and two answers, both available in the reading itself.
        const lesson=visual.querySelector('.art-lesson')?.cloneNode(true);
        lesson?.querySelectorAll('.practice-cell,.line-cue').forEach(node=>node.remove());
        const cue=visual.nextElementSibling?.matches('template.figure-notes')?visual.nextElementSibling.innerHTML:'';
        const artNote=lesson?cue+'<details class="note-guide"><summary>Walk through the figure</summary>'+lesson.outerHTML+'</details>':cue;
        const evidence=node.matches('figure.visual-case')?node.querySelector('.figure-evidence'):null;
        frames.push({title:heading,source,nodes:[part],evidence,codePicture,
          notes:artNote+(part.dataset.labNote || (explanation+(node.matches('details')?answerNotes(node):'')))});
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
    // Keep a just-in-time reminder alongside the first slide that can use it.
    const recall=container===brief?document.getElementById('refresher'):container.querySelector(':scope > .recall-near');
    if(recall && frames[first]){
      const note=recall.cloneNode(true);
      note.className='note-guide note-recall';
      note.removeAttribute('id');
      note.open=false;
      note.querySelectorAll('details').forEach(child=>child.open=false);
      frames[first].notes+=note.outerHTML;
    }
    titles.forEach((text,i)=>{frames[first+i].title=text;frames[first+i].phase=container.dataset.teachingPhase||'Technical continuation';});
  }
  const brief=document.querySelector('.brief');
  titleFrames(hero,()=>frames.push({title:h1.textContent,source:'main',nodes:[...intro.content.children].map(clean),notes:prose(hero)+(hero.querySelector(".opening-note")?.innerHTML || "")}));
  if(brief)titleFrames(brief,()=>addContainer(brief,'The decision brief','decision-brief'));
  document.querySelectorAll('[data-present-source]').forEach(section=>titleFrames(section,()=>addContainer(section,section.querySelector('h2').textContent,section.id)));
  frames.forEach((frame,i)=>{const option=document.createElement('option');option.value=String(i);option.textContent=`${i+1}. ${frame.title}`;chooser.append(option);});
  let index=0;let showNotes=false;let closing=false;let ownsFullscreen=false;
  // A teacher can project the diagram after the short activity. Resolve its
  // slide from the actual figure, so reordering the lesson keeps the link.
  let returnToNotes=false;
  const projector=quick?.querySelector('.project-case');
  if(projector){
    const source=document.getElementById(projector.hash.slice(1));
    const slot=frames.findIndex(f=>f.evidence?.closest('figure')===source);
    if(source && slot>=0){
      projector.setAttribute('href','?present=1&slide='+(slot+1));
      projector.querySelector('span').textContent='Project slide '+(slot+1);
      projector.addEventListener('click',event=>{
        if(event.ctrlKey||event.metaKey||event.shiftKey||event.altKey||event.button!==0)return;
        event.preventDefault();
        returnToNotes=true;
        index=slot;
        showNotes=false;
        open();
      });
    }
  }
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
        // Short windows can scroll. Preserve legible labels on the diagram.
        const minimum=figure.matches('.visual-case')
          ? svg.viewBox.baseVal.height*Math.min(Math.max(1,body.clientWidth-10)/600,.77)
          : 100;
        svg.style.maxHeight=`${Math.max(minimum,body.clientHeight-other-parseFloat(style.paddingTop)-parseFloat(style.paddingBottom)-4)}px`;
      }
    });
    if(window.innerWidth<700){
      dialog.querySelector('.slide-scroll-hint').hidden=body.scrollHeight<=body.clientHeight+2;
      return;
    }
    const base=parseFloat(getComputedStyle(body).fontSize);
    // An equation has its own scroll area. The surrounding paragraph can fit
    // while the last term of a long equation is still outside the projector.
    const lines=[...body.querySelectorAll('.math-line')];
    const withinWidth=()=>lines.every(e=>e.scrollWidth<=e.clientWidth+2);
    for(let size=base;size>=22;size-=1){
      body.style.fontSize=`${Math.max(22,Math.floor(size))}px`;
      if(body.scrollHeight<=body.clientHeight+2 && body.scrollWidth<=body.clientWidth+2 && withinWidth())break;
    }
    if(body.scrollHeight>body.clientHeight+2 && body.querySelector('table'))body.classList.add('compact-table');
    dialog.querySelector('.slide-scroll-hint').hidden=body.scrollHeight<=body.clientHeight+2 && body.scrollWidth<=body.clientWidth+2;
  }
  function address(){
    const u=new URL(location.href),frame=frames[index];
    u.searchParams.set('present','1');
    u.searchParams.set('slide',String(index+1));
    if(frame.codePicture && !frame.showEvidence)u.searchParams.set('view','diagram');
    else if(frame.evidence && frame.showEvidence)u.searchParams.set('view','source');
    else u.searchParams.delete('view');
    replaceAddress(u);
  }
  function frameContent(frame){
    if(frame.evidence && frame.showEvidence)return [...frame.evidence.children];
    if(frame.codePicture && !frame.showEvidence)return [frame.codePicture];
    return frame.nodes;
  }
  function slideCopies(frame){
    const copies=frameContent(frame).map(clean);
    if(frame.codePicture && frame.showEvidence){
      const options=[...frame.codePicture.querySelectorAll('[data-source-line]')];
      const selected=options.find(b=>b.dataset.choice===frame.choice)||options[0];
      if(selected)markLine(copies[0],selected.dataset.sourceLine);
    }
    return copies;
  }
  function drawView(frame, showEvidence=frame.showEvidence){
    frame.showEvidence=showEvidence;
    const label=frame.codePicture?'code':frame.evidence?.dataset.label;
    body.classList.toggle('source-view',showEvidence && !!frame.evidence);
    viewMessage.textContent='';
    body.replaceChildren(...slideCopies(frame));
    prepareChoices(body,frame.choice,choice=>{frame.choice=choice;fit()});
    body.scrollTop=0;
    if(!label && document.activeElement===viewButton)stage.focus({preventScroll:true});
    viewButton.hidden=!label;
    viewButton.dataset.view=showEvidence?'evidence':'picture';
    if(label)viewButton.textContent=showEvidence?'Show diagram':'Show '+label;
  }
  viewButton.addEventListener('click',()=>{
    const frame=frames[index];
    const label=frame.codePicture?'code':frame.evidence?.dataset.label;
    if(!label)return;
    const showEvidence=viewButton.dataset.view==='picture';
    drawView(frame,showEvidence);
    address();
    const number=body.querySelector('.linked-line')?.dataset.n;
    viewMessage.textContent=number?'Original code. Line '+number+' is marked.':
      (showEvidence?'Showing the '+label+'.':'Showing the diagram.');
    fit();
  });
  function render(next){
    index=Math.max(0,Math.min(frames.length-1,next));const frame=frames[index];
    title.textContent=frame.title;phase.textContent=frame.phase;drawView(frame);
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
  function open(requestedView){
    if(!dialog.open){
      // Remember diagrams while comparing slides. Start a fresh class on the
      // original evidence, with no state stored across presentation sessions.
      for(const frame of frames){
        frame.choice=null;
        frame.showEvidence=!!frame.codePicture;
      }
      if(requestedView==='diagram' && frames[index].codePicture)frames[index].showEvidence=false;
      if(requestedView==='source' && frames[index].evidence)frames[index].showEvidence=true;
      dialog.showModal();
    }
    document.documentElement.classList.add('presenting');
    render(index);
    stage.focus();
  }
  function close(destination){
    if(closing)return;closing=true;
    if(ownsFullscreen && document.fullscreenElement===document.documentElement)document.exitFullscreen().catch(()=>{});
    dialog.close();document.documentElement.classList.remove('presenting');
    const u=new URL(location.href);u.searchParams.delete('present');u.searchParams.delete('slide');u.searchParams.delete('view');
    const id=typeof destination==='string'?destination:(returnToNotes?'quick-notes':frames[index].source);
    returnToNotes=false;
    u.hash=id;replaceAddress(u);
    const source=revealSection(id);
    if(source){
      if(id==='quick-notes')projector.focus({preventScroll:true});
      else{
        source.tabIndex=-1;
        source.focus({preventScroll:true});
      }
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
  dialog.querySelector('[data-slide-read]').addEventListener('click',()=>{
    // Land at this example even when several slides share a section.
    const figure=frames[index].codePicture||frames[index].evidence?.closest('figure.visual-case');
    if(figure?.matches('.py-picture'))figure.closest('.py-step').open=true;
    const options=figure?.querySelectorAll('.case-choices button') || [];
    const current=Array.from(options).find(b=>b.dataset.choice===frames[index].choice);
    if(current||options.length)showChoice(figure,current||options[0]);
    close(figure?.id || frames[index].source);
  });
  notes.addEventListener('click',event=>{
    const jump=event.target.closest('[data-lab-detail]');
    if(!jump || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey)return;
    event.preventDefault();
    const step=document.getElementById(jump.hash.slice(1));
    if(step){step.open=true;close(step.id);}
  });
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
  const print=dialog.querySelector('[data-slide-print]');
  print.title='Print the deck with the views and examples you chose during this presentation.';
  print.addEventListener('click',()=>{
    document.getElementById('printed-slides')?.remove();
    const deck=document.createElement('div');
    deck.id='printed-slides';
    frames.forEach((frame,i)=>{
      const page=document.createElement('section');
      const label=document.createElement('p');
      label.className='print-slide-label';
      label.textContent=`${h1.textContent} · ${i+1}/${frames.length}`;
      const heading=document.createElement('h2');
      heading.textContent=frame.title;
      page.append(label,heading,...slideCopies(frame));
      const figure=page.querySelector('figure.visual-case');
      const group=figure?.querySelector('.case-choices');
      if(group){
        const buttons=[...group.querySelectorAll('[data-choice]')];
        const chosen=buttons.find(b=>b.dataset.choice===frame.choice)||buttons[0];
        showChoice(figure,chosen);
        label.textContent+=' · '+chosen.textContent.trim();
        group.remove();
      }
      deck.append(page);
    });
    document.body.append(deck);document.body.classList.add('printing-slides');window.print();
  });
  window.addEventListener('afterprint',()=>{document.body.classList.remove('printing-slides');document.getElementById('printed-slides')?.remove();});
  const params=new URLSearchParams(location.search);
  if(params.get('present')==='1'){
    index=Math.max(0,Math.min(frames.length-1,(parseInt(params.get('slide'),10)||1)-1));
    open(params.get('view'));
  }
})();

// Optional reading tools. All examples and their checks work without this script.
(() => {
  const errors=document.getElementById('python-errors');
  if(errors){
    const reveal=()=>{
      const help=document.getElementById(location.hash.slice(1));
      if(help===errors || help?.matches('details.warm-task,#python-symbols,details.syntax-example')){
        if(help.matches('.syntax-example'))help.parentElement.open=true;
        help.open=true;
        requestAnimationFrame(()=>help.scrollIntoView({block:'start'}));
      }
    };
    window.addEventListener('hashchange',reveal);
    reveal();
  }
  document.querySelectorAll('main figure.lesson-art, main figure.course-plot').forEach(figure=>{
    const canvas=figure.querySelector('.art-canvas');
    const tools=figure.querySelector('.figure-tools');
    if(!canvas || !tools || tools.querySelector('.art-size'))return;
    const button=document.createElement('button');
    button.type='button';
    button.className='art-size';
    const name=tools.querySelector('.art-lesson > p > strong')?.textContent || 'diagram';
    function label(large){
      button.textContent=large?'Fit width':'Enlarge';
      button.setAttribute('aria-label',button.textContent+' · '+name);
      button.setAttribute('aria-pressed',String(large));
    }
    label(false);
    const hint=document.createElement('span');
    hint.className='art-pan-hint';
    hint.textContent='Scroll sideways to read the diagram. Choose Fit width to return.';
    hint.hidden=true;
    canvas.after(hint);
    tools.prepend(button);
    function setSize(large,centre=0){
      canvas.classList.toggle('large',large);
      label(large);
      if(large){
        hint.hidden=false;
        canvas.setAttribute('tabindex','0');
        canvas.setAttribute('role','region');
        canvas.setAttribute('aria-label',name+'. Use left and right arrow keys to move across the figure. Escape returns to fit width.');
        canvas.scrollLeft=centre*canvas.scrollWidth-canvas.clientWidth/2;
        canvas.focus({preventScroll:true});
      }else{
        canvas.removeAttribute('tabindex');
        canvas.removeAttribute('role');
        canvas.removeAttribute('aria-label');
        hint.hidden=true;
        canvas.scrollLeft=0;
        button.focus({preventScroll:true});
      }
      requestAnimationFrame(()=>{
        if(!canvas.isConnected)return;
        const box=canvas.getBoundingClientRect();
        if(box.top<100 || box.bottom>window.innerHeight-60)canvas.scrollIntoView({block:'center'});
        if(!large && button.getBoundingClientRect().bottom>window.innerHeight)
          button.scrollIntoView({block:'nearest'});
      });
    }
    button.addEventListener('click',()=>setSize(!canvas.classList.contains('large')));
    // The same control is available below every small figure. A tap on a
    // particular bar or label centres it while preserving native pan/zoom.
    canvas.addEventListener('click',event=>{
      if(canvas.classList.contains('large')||!button.offsetWidth||
         !event.target.closest('svg')||event.ctrlKey||event.metaKey||
         event.altKey||event.shiftKey||window.getSelection()?.isCollapsed===false)return;
      const rect=canvas.querySelector('svg').getBoundingClientRect();
      if(rect.width>0)setSize(true,(event.clientX-rect.left)/rect.width);
    });
    canvas.addEventListener('keydown',event=>{
      if(event.key==='Escape'&&canvas.classList.contains('large')){
        event.preventDefault();
        setSize(false);
      }
    });
  });
  // A single operation at a time, with all intermediate results available
  // without scripting and on paper. Only the complete cell is a copy target.
  document.querySelectorAll('details.py-split').forEach(trace=>{
    const controls=trace.querySelector('.py-moves');
    if(!controls||controls.dataset.ready)return;
    const items=Array.from(trace.querySelectorAll('.py-piece'));
    const previous=controls.querySelector('.py-prev');
    const next=controls.querySelector('.py-next');
    const all=controls.querySelector('.py-all');
    const count=controls.querySelector('.py-count');
    let current=0, expanded=false;
    function draw(){
      const end=items.length-1;
      const from=document.activeElement;
      for(const [i,item] of items.entries()){
        item.classList.toggle('py-away',!expanded&&i!==current);
      }
      previous.hidden=next.hidden=expanded;
      previous.disabled=current===0;
      next.disabled=current===end;
      all.textContent=expanded?'One at a time':'Show all';
      all.setAttribute('aria-pressed',String(expanded));
      count.textContent=expanded?'All '+items.length+' parts':'Part '+(current+1)+' of '+items.length;
      if(!expanded&&from===next&&next.disabled)previous.focus({preventScroll:true});
      if(!expanded&&from===previous&&previous.disabled)next.focus({preventScroll:true});
      if(controls.dataset.ready){
        const y=controls.getBoundingClientRect().top;
        if(y>Math.max(195,innerHeight*.4)||y<60)controls.scrollIntoView({block:'start',behavior:'instant'});
      }
    }
    previous.addEventListener('click',()=>{if(current>0){current--;draw()}});
    next.addEventListener('click',()=>{if(current+1<items.length){current++;draw()}});
    all.addEventListener('click',()=>{expanded=!expanded;draw()});
    draw();
    controls.dataset.ready='yes';
    controls.hidden=false;
  });
  // Give a learner only complete, runnable blocks. Fragments and outputs have no copy button.
  const runnable='.py-whole>pre,.py-probe>pre,.py-case>pre,.py-primer>pre,.py-help>pre';
  document.querySelectorAll(runnable).forEach(pre=>{
    const code=pre.querySelector('code');
    if(!code||pre.nextElementSibling?.matches('.copy-python'))return;
    const row=document.createElement('div');
    row.className='copy-python';
    const button=document.createElement('button');
    button.type='button';
    button.textContent='Copy code';
    const reply=document.createElement('span');
    reply.setAttribute('role','status');
    let timer;
    row.append(button,reply);
    pre.after(row);
    button.addEventListener('click',async()=>{
      clearTimeout(timer);
      try{
        await navigator.clipboard.writeText(code.textContent);
        reply.textContent='Copied';
      }catch{
        const selection=window.getSelection();
        if(selection){
          selection.removeAllRanges();
          const range=new Range();
          range.selectNodeContents(code);
          selection.addRange(range);
          reply.textContent='Selected. Use Copy on your device.';
        }else reply.textContent='Select the code above to copy it.';
      }
      timer=setTimeout(()=>{reply.textContent='';},4500);
    });
  });
})();

