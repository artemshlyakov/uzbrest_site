'use strict';

const booking = document.querySelector('#booking-dialog');
const gallery = document.querySelector('#gallery-dialog');
const mobileNav = document.querySelector('#mobile-nav');
const navToggle = document.querySelector('.nav-toggle');
let navCloseTimer;
function setNav(open) {
  if (!navToggle) return;
  clearTimeout(navCloseTimer);
  navToggle.setAttribute('aria-expanded', String(open));
  navToggle.setAttribute('aria-label', open ? 'Закрыть навигацию' : 'Открыть навигацию');
  mobileNav.inert = !open;
  if (open) {
    mobileNav.hidden = false;
    void mobileNav.offsetHeight;
    mobileNav.classList.add('is-open');
  } else {
    mobileNav.classList.remove('is-open');
    navCloseTimer = setTimeout(() => { mobileNav.hidden = true; }, 320);
  }
}
navToggle?.addEventListener('click', () => setNav(navToggle.getAttribute('aria-expanded') !== 'true'));
mobileNav?.querySelectorAll('a').forEach(link => link.addEventListener('click', () => setNav(false)));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && navToggle?.getAttribute('aria-expanded') === 'true') {
    setNav(false);
    navToggle.focus();
  }
});
window.matchMedia('(min-width:621px)').addEventListener('change', event => {
  if (event.matches) setNav(false);
});
if (mobileNav) mobileNav.inert = true;

function syncDialogState() {
  document.body.classList.toggle('modal-open', Boolean(document.querySelector('dialog[open]')));
}
document.querySelectorAll('[data-booking]').forEach(button => button.addEventListener('click', () => {
  setNav(false);
  booking.showModal();
  syncDialogState();
}));
document.querySelectorAll('dialog').forEach(dialog => {
  dialog.querySelector('[data-close]').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const bounds = dialog.getBoundingClientRect();
    if (event.clientX < bounds.left || event.clientX > bounds.right || event.clientY < bounds.top || event.clientY > bounds.bottom) dialog.close();
  });
  dialog.addEventListener('close', syncDialogState);
});

if ('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
  document.body.classList.add('has-motion');
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add('is-visible');
      observer.unobserve(entry.target);
    });
  }, { threshold: 0.12 });
  document.querySelectorAll('.reveal').forEach(element => observer.observe(element));
}

if (location.hash === '#menu/all') location.replace(new URL('menu/', document.baseURI));
booking.querySelectorAll('a').forEach(a => a.addEventListener('click', () => booking.close()));

// Map and analytics have independent grants. The old map-only preference never enables analytics.
const notice = document.querySelector('#cookie-notice');
const privacy = document.querySelector('#privacy');
const gate = document.querySelector('.map-gate');
const preference = 'basilik-consent-v2';
const maps = document.querySelector('#allow-map');
const metrics = document.querySelector('#allow-metrics');
const lifetime = 180 * 86400000;
function readChoice() {
  try {
    localStorage.removeItem('basilik-map-v1');
    const saved = JSON.parse(localStorage.getItem(preference));
    if (saved?.until > Date.now() && typeof saved.map === 'boolean' &&
        typeof saved.metrics === 'boolean') return saved;
    localStorage.removeItem(preference);
  } catch { /* Private browsing may disable storage. */ }
  return null;
}
let mapConsent = false;
function updateMap() {
  const panel = gate.parentElement;
  const frame = panel.querySelector('iframe');
  gate.hidden = mapConsent;
  if (!mapConsent || panel.hidden) {
    frame?.remove();
  } else if (!frame) {
    const map = document.createElement('iframe');
    const address = document.querySelector('.city-copy p').textContent;
    map.title = 'Яндекс Карты — ' + address;
    map.loading = 'lazy';
    map.referrerPolicy = 'no-referrer';
    map.src = panel.dataset.widget;
    gate.after(map);
  }
}
let choice;
function applyChoice(value) {
  choice = value;
  notice.hidden = Boolean(value);
  mapConsent = !!value?.map;
  if (gate) updateMap();
  window.setBazilikAnalytics?.(!!value?.metrics);
}
applyChoice(readChoice());
window.addEventListener('storage', e => {
  if (e.key === preference || !e.key) applyChoice(readChoice());
});
window.addEventListener('pageshow', event => {
  if (event.persisted) applyChoice(readChoice());
});
document.querySelectorAll('[data-settings]').forEach(button => button.onclick = () => {
  maps.checked = mapConsent;
  metrics.checked = !!choice?.metrics;
  privacy.showModal();
  syncDialogState();
});
document.querySelectorAll('[data-consent]').forEach(button => button.onclick = () => {
  const action = button.dataset.consent;
  const value = {
    map: action === 'save' ? maps.checked : action === 'yes',
    metrics: action === 'save' ? metrics.checked : action === 'yes',
    until: Date.now() + lifetime
  };
  try {
    localStorage.setItem(preference, JSON.stringify(value));
  } catch { /* The choice still applies on this page. */ }
  privacy.close();
  applyChoice(value);
});

// Both galleries follow the finger using the browser's native scrolling and snapping.
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
const stage = gallery.querySelector('.viewport');
const zoom = gallery.querySelector('.viewer-zoom');
const pages = JSON.parse(document.querySelector('#menu-pages').textContent);
const photos = JSON.parse(document.querySelector('#photos')?.textContent || '[]');
const album = document.querySelector('.album-track');
let slides = [], current = 0;

function position(track) {
  return Math.max(0, Math.min(track.children.length - 1, Math.round(track.scrollLeft / track.clientWidth)));
}
function goTo(track, index, instant = false) {
  const count = track.children.length;
  const target = (index + count) % count;
  track.scrollTo({left: track.clientWidth * target, behavior: instant || reducedMotion.matches ? 'instant' : 'smooth'});
}
function zoomTo(on) {
  const frame = stage.children[current];
  if (!frame) return;
  if (on) frame.querySelector('img').src = slides[current].src;
  frame.classList.toggle('zoomed', on);
  stage.classList.toggle('zoom-active', on);
  zoom.textContent = on ? '−' : '+';
  zoom.setAttribute('aria-pressed', String(on));
  zoom.setAttribute('aria-label', on ? 'Уменьшить' : 'Увеличить');
  frame.scrollTo(0, 0);
}
function displaySlide(index) {
  current = index;
  const item = slides[current];
  document.querySelector('#gallery-description').textContent = item.title;
  document.querySelector('#gallery-count').textContent = slides.length > 1 ? (current + 1) + ' / ' + slides.length : '';
  // Only the visible frame needs the large file. Preload adjacent previews.
  for (const n of [current, current - 1, current + 1]) {
    const slide = slides[n];
    if (!slide) continue;
    const image = stage.children[n].firstChild;
    if (n === current && stage.clientWidth > 720) {
      image.src = slide.src;
    } else if (!image.hasAttribute('src')) image.src = slide.preview || slide.src;
  }
}
function openViewer(list, index) {
  slides = list;
  stage.replaceChildren(...slides.map(slide => {
    const frame = document.createElement('div');
    const img = new Image();
    img.alt = slide.title;
    img.decoding = 'async';
    img.onerror = () => {
      img.onerror = null;
      if (slide.preview) img.src = slide.preview;
    };
    frame.append(img);
    return frame;
  }));
  gallery.querySelectorAll('[data-step]').forEach(b => b.hidden = slides.length < 2);
  gallery.showModal();
  syncDialogState();
  goTo(stage, index, true);
  displaySlide(index);
  zoomTo(false);
}
stage.addEventListener('scroll', () => {
  if (!gallery.open) return;
  const index = position(stage);
  if (current !== index) {
    zoomTo(false);
    displaySlide(index);
  }
});
function step(delta) {
  zoomTo(false);
  goTo(stage, current + delta);
}
zoom.onclick = () => zoomTo(!stage.classList.contains('zoom-active'));
gallery.querySelectorAll('[data-step]').forEach(b => b.onclick = () => step(Number(b.dataset.step)));
gallery.onkeydown = e => {
  if (stage.classList.contains('zoom-active')) return;
  if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
    e.preventDefault();
    step(e.key === 'ArrowLeft' ? -1 : 1);
  }
};
gallery.addEventListener('close', () => {
  if (album && slides === photos) goTo(album, current, true);
  stage.classList.remove('zoom-active');
  stage.replaceChildren();
});
const courtyard = document.querySelector('.courtyard-photo');
if (courtyard) courtyard.onclick = () => openViewer([{
  title:'Роспись зала чайханы «Базилик»', src:'assets/venue/mural.webp', preview:'assets/venue/mural-small.webp'
}], 0);

function viewerLink(link, list, index) {
  link.onclick = e => {
    if (e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    openViewer(list, index);
  };
}
document.querySelectorAll('#full-menu-page [data-sheet]').forEach(link => viewerLink(link, pages, Number(link.dataset.sheet)));
const kitchen = document.querySelector('.kitchen-photo');
if (kitchen) {
  const photo = photos.find(item => item.src === kitchen.getAttribute('href'));
  if (photo) viewerLink(kitchen, [photo], 0);
}
if (album) {
  const count = document.querySelector('.album-bar output');
  album.querySelectorAll('a').forEach((link, index) => viewerLink(link, photos, index));
  function updateAlbum() {
    const number = position(album) + 1;
    count.textContent = number + ' / ' + photos.length;
    album.parentElement.style.setProperty('--progress', (number * 100 / photos.length) + '%');
  }
  updateAlbum();
  album.addEventListener('scroll', () => {
    if (parseInt(count.textContent, 10) !== position(album) + 1) updateAlbum();
  });
  document.querySelectorAll('[data-move]').forEach(b => b.onclick = () => goTo(album, position(album) + Number(b.dataset.move)));
}

// The route and its moving point use the same coordinates as the painted scene.
if (gate) {
  const toggle = document.querySelector('.map-switch');
  const walk = document.querySelector('#walk');
  const picture = walk.querySelector('img');
  const line = walk.querySelector('path');
  const point = walk.querySelector('.traveller');
  const length = line.getTotalLength();
  let animation;
  function paint(progress) {
    const pos = line.getPointAtLength(length * progress);
    line.style.strokeDasharray = (length * progress) + ' ' + (length + 1);
    point.setAttribute('cx', pos.x);
    point.setAttribute('cy', pos.y);
  }
  function trace() {
    cancelAnimationFrame(animation);
    if (reducedMotion.matches || walk.hidden) return paint(1);
    const start = performance.now();
    function draw(now) {
      const t = Math.min(1, Math.max(0, (now - start) / 3200));
      paint(t * t * (3 - 2 * t));
      if (t < 1) animation = requestAnimationFrame(draw);
    }
    draw(start);
  }
  if ('IntersectionObserver' in window) {
    if (!reducedMotion.matches) paint(0);
    const observer = new IntersectionObserver(entries => {
      if (!entries.some(entry => entry.intersectionRatio >= .4)) return;
      observer.disconnect();
      if (picture.complete) trace();
      else picture.addEventListener('load', trace, {once:true});
    }, {threshold:.4});
    observer.observe(walk);
  }
  reducedMotion.addEventListener('change', trace);
  toggle.hidden = false;
  const buttons = toggle.querySelectorAll('button');
  buttons.forEach(button => button.onclick = () => {
    if (button.getAttribute('aria-pressed') === 'true') return;
    buttons.forEach(item => {
      item.setAttribute('aria-pressed', String(item === button));
      document.getElementById(item.getAttribute('aria-controls')).hidden = item !== button;
    });
    updateMap();
    trace();
  });
}

// Keep the pre-opening announcement accurate until 07:00 in Vladimir.
const announcement = document.querySelector('.opening-verb');
if (announcement && Date.now() < Date.parse('2026-12-22T07:00:00+03:00')) {
  announcement.textContent = 'Открываемся';
}

const kitchenClips = document.querySelector('#kitchen-clips');
const filmControls = document.querySelector('.films-controls');
const filmHint = document.querySelector('.films-hint');
if (kitchenClips && filmControls && kitchenClips.children.length > 3) {
  const [previous, next] = filmControls.querySelectorAll('button');

  function updateFilmControls() {
    const end = kitchenClips.scrollWidth - kitchenClips.clientWidth;
    previous.disabled = kitchenClips.scrollLeft <= 1;
    next.disabled = kitchenClips.scrollLeft >= end - 1;
    if (filmHint) {
      filmHint.hidden = end <= 1;
      const progress = end > 0 ? Math.max(0, Math.min(1, kitchenClips.scrollLeft / end)) : 0;
      filmHint.style.setProperty('--film-progress', `${progress * 70}%`);
    }
  }

  filmControls.hidden = false;
  filmControls.querySelectorAll('[data-film-step]').forEach(button => {
    button.addEventListener('click', () => {
      const [first, second] = kitchenClips.children;
      const step = second.offsetLeft - first.offsetLeft;
      kitchenClips.scrollBy({
        left: step * Number(button.dataset.filmStep),
        behavior: reducedMotion.matches ? 'instant' : 'smooth'
      });
    });
  });
  kitchenClips.addEventListener('scroll', updateFilmControls, {passive: true});
  new ResizeObserver(updateFilmControls).observe(kitchenClips);
  updateFilmControls();
}

// Posters are local images. No video requests until a guest chooses a clip.
const film = document.querySelector('#film');
if (film?.showModal) {
  const player = film.querySelector('video');
  document.querySelectorAll('.clip').forEach(link => link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    film.querySelector('#film-title').textContent = link.querySelector('strong').textContent;
    player.poster = link.querySelector('img').src;
    player.src = link.href;
    film.showModal();
    syncDialogState();
    player.play().catch(() => { /* The native play control remains available. */ });
  }));
  film.addEventListener('close', () => {
    player.pause();
    player.removeAttribute('src');
    player.load();
  });
}
