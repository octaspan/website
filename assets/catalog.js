/* Training catalog: filters, views, syllabus drawer, region tabs */
(function(){
  const grid = document.getElementById('cardGrid');
  if(!grid) return;
  const $ = (id)=>document.getElementById(id);
  const cards = Array.from(grid.querySelectorAll('.card'));
  const byId = Object.fromEntries(cards.map(c=>[c.id,c]));
  const t = (s)=> typeof tr === 'function' ? tr(s) : s;
  const KEYS = { fam:'track', format:'format', dur:'duration', std:'std', ind:'industry' };
  const active = Object.fromEntries(Object.keys(KEYS).map(k=>[k,new Set()]));
  let view = 'role';

  /* ---- filters: OR within a group, AND across groups ---- */
  function apply(){
    let n = 0;
    cards.forEach(c=>{
      const ok = Object.entries(active).every(([k,set])=> !set.size || (c.dataset[k]||'').split(' ').some(v=>set.has(v)));
      c.hidden = !ok; if(ok) n++;
      document.querySelector('[data-row="'+c.id+'"]').hidden = !ok;
    });
    document.querySelectorAll('[data-filter]').forEach(p=>p.setAttribute('aria-pressed', active[p.dataset.filter].has(p.dataset.value)));
    $('filterCount').textContent = n + ' ' + t(n === 1 ? 'programme' : 'programmes');
    $('filterClear').hidden = !Object.values(active).some(s=>s.size);
    $('catalogEmpty').hidden = n > 0;
    grid.hidden = view === 'delivery' || !n;
    $('deliveryView').hidden = view !== 'delivery' || !n;
  }
  function setView(v){
    view = v;
    if(v !== 'industry') active.ind.clear();
    $('catalog').dataset.view = v;
    document.querySelectorAll('.view').forEach(b=>b.setAttribute('aria-pressed', b.dataset.view === v));
    apply();
  }
  function fromUrl(params){
    Object.values(active).forEach(s=>s.clear());
    Object.entries(KEYS).forEach(([k,name])=>{ const v = params.get(name); if(v) active[k].add(v); });
    setView(active.ind.size ? 'industry' : 'role');
  }

  /* ---- syllabus drawer ---- */
  const drawer = $('syllabus');
  function openDrawer(id){
    const c = byId[id]; if(!c) return;
    $('sylCode').textContent = c.querySelector('.track-code').textContent;
    $('sylTitle').textContent = c.querySelector('.track-title strong').textContent;
    $('sylBody').innerHTML = c.querySelector('.track-detail').innerHTML;
    drawer.className = 'syl fam-' + c.dataset.fam;
    if(!drawer.open) drawer.showModal();
    drawer.scrollTop = 0;
    document.documentElement.classList.add('no-scroll');
  }
  drawer.addEventListener('close', ()=>{
    document.documentElement.classList.remove('no-scroll');
    if(byId[location.hash.slice(1)]) history.replaceState(null,'',location.pathname+location.search);
  });
  drawer.addEventListener('click', (e)=>{ if(e.target === drawer) drawer.close(); }); // backdrop
  $('sylClose').addEventListener('click', ()=>drawer.close());
  const openFromHash = ()=> openDrawer(location.hash.slice(1));
  window.addEventListener('hashchange', openFromHash);

  /* ---- clicks ---- */
  document.addEventListener('click', (e)=>{
    const open = e.target.closest('[data-open]'); if(open) return openDrawer(open.dataset.open);
    const pill = e.target.closest('[data-filter]');
    if(pill){ const set = active[pill.dataset.filter], v = pill.dataset.value; set.has(v) ? set.delete(v) : set.add(v); return apply(); }
    const v = e.target.closest('.view'); if(v) return setView(v.dataset.view);
    // menu links that point back into this page filter or open without reloading
    const link = e.target.closest('a[href^="courses.html"], a[href^="#"]');
    if(!link || link.hasAttribute('download')) return;
    const url = new URL(link.getAttribute('href'), location.href);
    if(url.searchParams.has('tab')) return;
    const target = url.hash.slice(1);
    if(Object.values(KEYS).some(k=>url.searchParams.has(k))){ e.preventDefault(); closeMenus(); fromUrl(url.searchParams); $('catalog').scrollIntoView(); }
    else if(byId[target]){ e.preventDefault(); closeMenus(); openDrawer(target); }
    else if(target && $(target)){ e.preventDefault(); closeMenus(); $(target).scrollIntoView(); }
  });
  function closeMenus(){ if(typeof closeAllMega === 'function') closeAllMega(); if(typeof closeDrawer === 'function') closeDrawer(); }
  $('filterClear').addEventListener('click', ()=>{ Object.values(active).forEach(s=>s.clear()); apply(); });
  $('filterToggle').addEventListener('click', ()=>{
    const open = $('filterbar').classList.toggle('open'); $('filterToggle').setAttribute('aria-expanded', open);
  });

  /* ---- region tabs (click and arrow keys) ---- */
  const tabs = Array.from(document.querySelectorAll('.rtab'));
  function pickTab(b){
    tabs.forEach(x=>{ const on = x === b; x.setAttribute('aria-selected', on); x.tabIndex = on ? 0 : -1; $(x.getAttribute('aria-controls')).hidden = !on; });
  }
  tabs.forEach((b,i)=>{
    b.addEventListener('click', ()=>pickTab(b));
    b.addEventListener('keydown', (e)=>{
      const step = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if(!step) return;
      const next = tabs[(i + step + tabs.length) % tabs.length]; pickTab(next); next.focus();
    });
  });

  /* ---- keep the filter bar just under the sticky header ---- */
  const header = document.querySelector('header.masthead');
  const measure = ()=> document.documentElement.style.setProperty('--header-h', (header ? header.offsetHeight : 0) + 'px');
  window.addEventListener('resize', measure); window.addEventListener('load', ()=>{ measure(); openFromHash(); });
  measure(); fromUrl(new URLSearchParams(location.search));
})();
