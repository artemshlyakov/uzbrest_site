'use strict';
(() => {
  // Only painted walls receive vines. The evening picture and footer stay clear.
  const walls = [...document.querySelectorAll('.hero-shell,#place,#menu,#visit,#full-menu-page')];
  function pendant(className) {
    const node = document.createElement('span');
    node.className = 'pendant ' + className;
    node.setAttribute('aria-hidden', 'true');
    const img = document.createElement('img');
    img.src = 'assets/optimized/orange-pendant.webp';
    img.loading = 'lazy'; img.alt = ''; img.width = 480; img.height = 640; img.decoding = 'async';
    node.append(img);
    return node;
  }
  walls.forEach(section => {
    const wall = document.createElement('div');wall.className = 'vine-wall';wall.setAttribute('aria-hidden','true');section.prepend(wall);
  });
  // Each pendant is parented to the actual edge it hangs from.
  document.querySelector('.hero').append(pendant('ceiling-pendant'));
  const ribbon = document.createElement('span');ribbon.className='ribbon-lights';ribbon.setAttribute('aria-hidden','true');
  ribbon.append(pendant('ribbon-pendant ribbon-pendant--one'),pendant('ribbon-pendant ribbon-pendant--two'));
  document.querySelector('.ticker').append(ribbon);
  const scene = document.createElement('div');scene.className='scene-lights';scene.setAttribute('aria-hidden','true');
  scene.append(pendant('scene-pendant scene-pendant--one'),pendant('scene-pendant scene-pendant--two'));
  document.querySelector('#evening').append(scene);
  document.querySelector('.route-illustration').append(pendant('frame-pendant'));
  document.querySelector('.catalog-heading').append(pendant('art-pendant'));
  function mountCategoryLights() {
    document.querySelectorAll('.catalog-group-title').forEach(title => {
      if (!title.querySelector('.category-pendant')) title.append(pendant('category-pendant'));
    });
  }
  new MutationObserver(mountCategoryLights).observe(document.querySelector('#catalog-results'),{childList:true});
  mountCategoryLights();
  // Align the two different stems across adjoining green wall sections.
  let frame=0;
  function align(){frame=0;walls.forEach(section=>{if(section.getClientRects().length)section.style.setProperty('--vine-offset',-(section.getBoundingClientRect().top+scrollY)+'px');});}
  function schedule(){if(!frame)frame=requestAnimationFrame(align);}
  const resize=new ResizeObserver(schedule);walls.forEach(section=>resize.observe(section));
  window.addEventListener('resize',schedule,{passive:true});document.fonts.ready.then(schedule);schedule();
  // Approved chandelier behaviour is unchanged.
  const fixture=document.querySelector('.place-light');
  if(fixture&&'IntersectionObserver'in window&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
    fixture.classList.add('fixture-waiting');
    const observer=new IntersectionObserver(entries=>{if(!entries.some(entry=>entry.isIntersecting))return;fixture.classList.remove('fixture-waiting');fixture.classList.add('fixture-arrived');observer.disconnect();},{threshold:.1});observer.observe(fixture);
  }
  // Stop decorative animation work when its scene is outside the viewport.
  if ('IntersectionObserver' in window) {
    const motion = new IntersectionObserver(entries => entries.forEach(entry => {
      entry.target.style.setProperty('--motion-state', entry.isIntersecting ? 'running' : 'paused');
    }));
    document.querySelectorAll('.hero-art,.scene-lights,.route-illustration').forEach(node => motion.observe(node));
  }
  document.addEventListener('visibilitychange', () => {
    document.documentElement.classList.toggle('page-idle', document.hidden);
  });
})();
