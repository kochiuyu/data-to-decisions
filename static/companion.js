'use strict';
// All text, interactions, checks and downloads are embedded at build time.
(() => {
  const main=document.getElementById('review-main');
  const menu=document.getElementById('lesson-switch');
  const nav=document.querySelector('.reader-nav');
  const header=document.querySelector('.reader-head');
  function anchorSpace(){
    // Large text can turn the menu into several rows. Keep the exercise visible.
    const height=Math.ceil(header.getBoundingClientRect().height);
    header.classList.toggle('unpinned',height>window.innerHeight/3);
    const pinned=getComputedStyle(header).position==='sticky';
    const space=(pinned?height:0)+16;
    document.documentElement.style.scrollPaddingTop=space+'px';
  }
  if(window.ResizeObserver)new ResizeObserver(anchorSpace).observe(header);
  window.addEventListener('resize',anchorSpace);
  const skip=document.getElementById('skip-topic');
  const files=JSON.parse(document.getElementById('course-files').textContent);
  const localFiles=new Map();
  let current=-1, prior=1, classroom=false, places=[], inFrame=false;
  function sourceURL(name){
    if(!localFiles.has(name)){
      const raw=atob(files[name]);
      const bytes=Uint8Array.from(raw,c=>c.charCodeAt(0));
      const type=name.endsWith('.ipynb')?'application/x-ipynb+json':name.endsWith('.csv')?'text/csv':name.endsWith('.pdf')?'application/pdf':'text/plain';
      localFiles.set(name,URL.createObjectURL(new Blob([bytes],{type})));
    }
    return localFiles.get(name);
  }
  function addActivity(number){
    /* CHARTS */
    if([1,3,10].includes(number)){
      /* TRIAL */
    }else{
      /* CHOICES */
    }
    const box=main.querySelector('#class-mode');
    const quick=main.querySelector('#quick');
    const result=quick.querySelector('#result');
    const invitation=result.innerHTML;
    box.checked=classroom;
    box.parentElement.hidden=false;
    function setup(){
      classroom=box.checked;
      if(classroom){
        result.innerHTML=invitation;
        quick.querySelectorAll('#pick button').forEach(b=>b.setAttribute('aria-pressed','false'));
      }
      quick.querySelectorAll('details').forEach(d=>d.open=d.id==='quick-example'&&!classroom);
    }
    setup();
    box.addEventListener('change',setup);
  }
  function addTools(){
    /* READING */
  }
  function indicate(){
    if(inFrame)return;
    inFrame=true;
    requestAnimationFrame(()=>{
      inFrame=false;
      const threshold=Math.min(210,window.innerHeight*.38);
      let active=0;
      places.forEach(([elem],i)=>{
        if(elem&&elem.getBoundingClientRect().top<threshold)active=i;
      });
      if(window.scrollY+window.innerHeight>=document.documentElement.scrollHeight-3)active=places.length-1;
      places.forEach(([,link],i)=>{if(i===active)link.setAttribute('aria-current','location');else link.removeAttribute('aria-current')});
    });
  }
  function openUnit(n){
    if(current>0)prior=current;
    current=n;
    main.dataset.number=String(n);
    main.replaceChildren(document.getElementById('unit-'+n).content.cloneNode(true));
    menu.value=String(n);
    document.title='Data to decisions · '+menu.selectedOptions[0].textContent;
    skip.href=n?'#'+n+'/quick':'#0/begin';
    nav.replaceChildren();
    places=[];
    const parts=n?[['quick','Example'],['figures','Figures'],['python','Python'],['files','Files']]:
                  [['begin','Basics'],['timeline','Weeks'],['notebooks','Notebooks']];
    for(const [target,name] of parts){
      const a=document.createElement('a');
      a.href='#'+n+'/'+target;
      a.textContent=name;
      nav.append(a);
      places.push([document.getElementById(target),a]);
    }
    if(n){
      addActivity(n);
    }else{
      const a=main.querySelector('.prior-lesson');
      a.href='#'+prior+'/python';
      a.textContent='Return to Lesson '+prior;
      const back=a.cloneNode(true);
      back.setAttribute('aria-label',a.textContent);
      back.textContent='Lesson '+prior;
      nav.append(back);
    }
    main.querySelectorAll('[data-file]').forEach(a=>a.href=sourceURL(a.dataset.file));
    addTools();
  }
  // Some file previews do not support fragment navigation. Keep lesson
  // changes inside the reader there. A saved file still gets normal URLs,
  // bookmarks, and the browser's Back and Forward controls.
  const preview=['about:','blob:','data:'].includes(location.protocol);
  function route(fragment=location.hash){
    const match=/^#(10|[0-9])\/([a-z0-9-]+)$/.exec(fragment);
    const n=match?Number(match[1]):1;
    const to=match?match[2]:'quick';
    if(n!==current)openUnit(n);
    const start=document.getElementById(n?'quick':'begin');
    const given=document.getElementById(to);
    const item=given&&main.contains(given)?given:start;
    main.querySelectorAll('figure.visual-case').forEach(f=>{
      f.classList.toggle('arrived','visual-'+f.dataset.art===item.id);
    });
    let cursor=item;
    while(cursor&&cursor!==main){
      if(cursor.tagName==='DETAILS')cursor.open=true;
      cursor=cursor.parentElement;
    }
    requestAnimationFrame(()=>{
      if(!main.contains(item))return;
      anchorSpace();
      if(item===start)window.scrollTo({top:0,behavior:'instant'});
      else item.scrollIntoView({behavior:'instant',block:'start'});
      if(match && document.activeElement!==menu){
        const target=item.tagName==='DETAILS'?item.querySelector('summary'):item;
        if(!target.hasAttribute('tabindex')&&target.tagName!=='SUMMARY')target.tabIndex=-1;
        target.focus({preventScroll:true});
      }
      indicate();
    });
  }
  menu.addEventListener('change',()=>{
    const id=menu.value;
    const next='#'+id+(id==='0'?'/begin':'/quick');
    if(preview)route(next);
    else location.hash=next;
  });
  document.addEventListener('click',evt=>{
    const link=evt.target.closest('a[href^="#"]');
    if(!link||evt.defaultPrevented||evt.button!==0||evt.metaKey||evt.ctrlKey||evt.altKey||evt.shiftKey)return;
    const fragment=link.getAttribute('href');
    if(preview||fragment===location.hash){evt.preventDefault();route(fragment)}
  });
  if('scrollRestoration' in history)history.scrollRestoration='manual';
  window.addEventListener('scroll',indicate,{passive:true});
  window.addEventListener('resize',indicate);
  window.addEventListener('pageshow',()=>{menu.value=String(current)});
  window.addEventListener('hashchange',()=>route());
  route();
})();
