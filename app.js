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

// The only optional third-party resource is the interactive city map.
const notice = document.querySelector('#cookie-notice');
const privacy = document.querySelector('#privacy');
const gate = document.querySelector('.map-gate');
const preference = 'basilik-map-v1';
const lifetime = 180 * 86400000;
function readChoice() {
  try {
    const saved = JSON.parse(localStorage.getItem(preference));
    if (saved?.until > Date.now() && ['yes','no'].includes(saved.value)) return saved.value;
    localStorage.removeItem(preference);
  } catch { /* Private browsing may disable storage. */ }
  return null;
}
function applyChoice(value) {
  notice.hidden = Boolean(value);
  document.querySelector('#choice-state').textContent = value === 'yes'
    ? 'Загрузка карты разрешена.' : 'Загрузка карты отключена.';
  if (!gate) return;
  const frame = gate.parentElement.querySelector('iframe');
  gate.hidden = value === 'yes';
  if (!gate.hidden) {
    frame?.remove();
  } else if (!frame) {
    const map = document.createElement('iframe');
    map.title = 'Яндекс Карты — Владимир';
    map.loading = 'lazy';
    map.referrerPolicy = 'no-referrer';
    map.src = 'https://yandex.ru/map-widget/v1/?ll=40.406635%2C56.129057&z=13&lang=ru_RU';
    gate.after(map);
  }
}
applyChoice(readChoice());
window.addEventListener('storage', e => {
  if (e.key === preference || !e.key) applyChoice(readChoice());
});
window.addEventListener('pageshow', event => {
  if (event.persisted) applyChoice(readChoice());
});
document.querySelectorAll('[data-settings]').forEach(button => button.onclick = () => {
  privacy.showModal();
  syncDialogState();
});
document.querySelectorAll('[data-consent]').forEach(button => button.onclick = () => {
  const value = button.dataset.consent;
  try {
    localStorage.setItem(preference, JSON.stringify({value, until: Date.now() + lifetime}));
  } catch { /* The choice still applies on this page. */ }
  privacy.close();
  applyChoice(value);
});

// One viewer for the printed menu, interior and Bukhara illustration.
const stage = gallery.querySelector('.viewport');
const zoom = gallery.querySelector('.viewer-zoom');
let slides = [], current = 0;
function zoomTo(on) {
  stage.classList.toggle('zoomed', on);
  zoom.textContent = on ? '−' : '+';
  zoom.setAttribute('aria-pressed', String(on));
  zoom.setAttribute('aria-label', on ? 'Уменьшить' : 'Увеличить');
  stage.scrollTo(0, 0);
}
function showSlide(delta) {
  current = (current + delta + slides.length) % slides.length;
  zoomTo(false);
  const slide = slides[current];
  const img = new Image();
  img.id = 'gallery-image';
  img.alt = slide.title;
  img.onerror = () => {
    img.onerror = null;
    if (slide.preview) img.src = slide.preview;
  };
  img.src = slide.src;
  stage.replaceChildren(img);
  document.querySelector('#gallery-description').textContent = slide.title;
  document.querySelector('#gallery-count').textContent = slides.length > 1 ? (current + 1) + ' / ' + slides.length : '';
  gallery.querySelectorAll('[data-step]').forEach(b => b.hidden = slides.length < 2);
}
function openViewer(list, index) {
  slides = list;
  current = index;
  showSlide(0);
  gallery.showModal();
  syncDialogState();
}
zoom.onclick = () => zoomTo(!stage.classList.contains('zoomed'));
gallery.querySelectorAll('[data-step]').forEach(b => b.onclick = () => showSlide(Number(b.dataset.step)));
gallery.onkeydown = e => {
  if (stage.classList.contains('zoomed')) return;
  if (e.key === 'ArrowLeft') showSlide(-1);
  if (e.key === 'ArrowRight') showSlide(1);
};
function swipe(node, move) {
  let start;
  node.addEventListener('touchstart', e => {
    start = e.touches.length === 1 ? e.touches[0] : null;
  }, {passive:true});
  node.addEventListener('touchend', e => {
    if (!start || node.classList.contains('zoomed')) return;
    const dx = e.changedTouches[0].clientX - start.clientX;
    const dy = e.changedTouches[0].clientY - start.clientY;
    if (Math.abs(dx) > Math.max(45, 1.5 * Math.abs(dy))) move(dx < 0 ? 1 : -1);
    start = null;
  }, {passive:true});
}
swipe(stage, showSlide);
const courtyard = document.querySelector('.courtyard-photo');
if (courtyard) courtyard.onclick = () => openViewer([{title:'Бухара. Минарет Калян',src:'assets/basilik/bukhara-illustration.webp'}], 0);
const pages = JSON.parse(document.querySelector('#menu-pages').textContent);
document.querySelectorAll('[data-sheet]').forEach(link => link.onclick = e => {
  if (e.ctrlKey || e.metaKey || e.shiftKey) return;
  e.preventDefault();
  openViewer(pages, Number(link.dataset.sheet));
});
const album = document.querySelector('.album');
if (album) {
  const photos = JSON.parse(document.querySelector('#photos').textContent);
  const cover = album.querySelector('.album-cover');
  let index = 0;
  gallery.addEventListener('close', () => {
    if (slides === photos) move(current - index);
  });
  function move(delta) {
    index = (index + delta + photos.length) % photos.length;
    const photo = photos[index];
    const img = cover.querySelector('img');
    img.src = photo.preview;
    img.alt = photo.title;
    cover.href = photo.src;
    album.querySelector('output').textContent = (index + 1) + ' / ' + photos.length;
  }
  cover.onclick = e => { e.preventDefault(); openViewer(photos, index); };
  album.querySelectorAll('[data-move]').forEach(b => b.onclick = () => move(Number(b.dataset.move)));
  swipe(cover, move);
}
