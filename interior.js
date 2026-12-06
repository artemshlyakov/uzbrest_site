'use strict';
// One continuous climbing pattern, aligned across section boundaries and routes.
(() => {
  const sections = [...document.querySelectorAll('.hero-shell,#place,#menu,#evening,#visit,.footer,#full-menu-page')];
  function lamp(className = '') {
    const node = document.createElement('div');
    node.className = 'room-lamp ' + className;
    node.setAttribute('aria-hidden', 'true');
    const img = document.createElement('img');
    img.src = 'assets/basilik/interior/orange-pendant.webp';
    img.alt = ''; img.width = 480; img.height = 640; img.decoding = 'async';
    node.append(img);
    return node;
  }
  sections.forEach(section => {
    const wall = document.createElement('div');
    wall.className = 'vine-wall'; wall.setAttribute('aria-hidden', 'true');
    section.prepend(wall);
    if (section.id !== 'full-menu-page') {
      const target = section.matches('.hero-shell') ? section.querySelector('.hero') : section;
      target.append(lamp('room-lamp--first'), lamp('room-lamp--second'));
    }
  });
  const catalog = document.querySelector('#full-menu-page');
  const catalogLights = document.createElement('div');
  catalogLights.className = 'catalog-lamps';catalogLights.setAttribute('aria-hidden','true');catalog.prepend(catalogLights);
  let frame = 0;
  function align() {
    frame = 0;
    sections.forEach(section => {
      if (!section.getClientRects().length) return;
      section.style.setProperty('--vine-offset', -(section.getBoundingClientRect().top + scrollY) + 'px');
    });
    if (catalog.getClientRects().length) {
      const count = Math.max(2, Math.ceil(catalog.offsetHeight / 1000));
      if (catalogLights.childElementCount !== count) {
        catalogLights.replaceChildren(...Array.from({length:count}, (_,i) => {
          const light = lamp(i % 2 ? 'catalog-lamp--left' : 'catalog-lamp--right');
          light.style.top = (i === 0 ? 8 : i * 1000 + 100) + 'px';
          return light;
        }));
      }
    }
  }
  function schedule() { if (!frame) frame = requestAnimationFrame(align); }
  const resize = new ResizeObserver(schedule);
  sections.forEach(section => resize.observe(section));
  window.addEventListener('resize', schedule, {passive:true});
  document.fonts.ready.then(schedule);
  schedule();
  const fixture = document.querySelector('.place-light');
  if (fixture && 'IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    fixture.classList.add('fixture-waiting');
    const observer = new IntersectionObserver(entries => {
      if (!entries.some(entry => entry.isIntersecting)) return;
      fixture.classList.remove('fixture-waiting');fixture.classList.add('fixture-arrived');observer.disconnect();
    }, {threshold:.1});
    observer.observe(fixture);
  }
})();
