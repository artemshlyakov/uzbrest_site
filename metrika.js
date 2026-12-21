// The local script is inert until the visitor opts in on the production domain.
(() => {
  if (location.origin !== 'https://bazilik33.ru') return;
  const id = 115239542;
  let active = false;
  let events, contacts, dialogs;
  const goal = name => {
    if (active) window.ym(id, 'reachGoal', name);
  };

  function observeGoals() {
    events = new AbortController();
    document.addEventListener('click', event => {
      const link = event.target.closest('a');
      if (!link) return;
      if (link.protocol === 'tel:') goal('click_phone');
      else if (link.classList.contains('map-route')) goal('build_route');
      else if (link.hostname === 'yandex.ru' && link.pathname.startsWith('/maps/')) goal('open_yandex_maps');
    }, {capture: true, signal: events.signal});

    const names = {'booking-dialog': 'open_booking', reader: 'open_menu_book'};
    if (document.querySelector('#full-menu-page')) goal('open_menu_list');
    else names['gallery-dialog'] = 'open_gallery';
    dialogs = new MutationObserver(changes => {
      for (const {target} of changes) if (target.open) goal(names[target.id]);
    });
    for (const key of Object.keys(names)) {
      const dialog = document.getElementById(key);
      if (dialog) dialogs.observe(dialog, {attributeFilter: ['open']});
    }

    const movie = document.querySelector('#film video');
    let playing = false;
    movie?.addEventListener('playing', () => {
      if (!playing) goal('play_video');
      playing = true;
    }, {signal: events.signal});
    movie?.addEventListener('emptied', () => { playing = false; }, {signal: events.signal});

    const address = document.querySelector('.visit-address');
    if (address && 'IntersectionObserver' in window) {
      contacts = new IntersectionObserver(entries => {
        if (entries.some(item => item.intersectionRatio >= 0.5)) {
          goal('view_contacts');
          contacts.disconnect();
        }
      }, {threshold: 0.5});
      contacts.observe(address);
    }
  }

  window.setBazilikAnalytics = enabled => {
    if (active === enabled) return;
    active = enabled;
    if (!active) {
      events.abort();
      dialogs.disconnect();
      contacts?.disconnect();
      window.ym(id, 'destruct');
      return;
    }
    if (!window.ym) {
      const ym = window.ym = function () { (ym.a = ym.a || []).push(arguments); };
      ym.l = Date.now();
      const tag = document.createElement('script');
      tag.async = true;
      tag.src = 'https://mc.yandex.ru/metrika/tag.js?id=' + id;
      tag.referrerPolicy = 'strict-origin';
      document.head.append(tag);
    }
    window.ym(id, 'init', {
      accurateTrackBounce: true, trackLinks: false, clickmap: false, webvisor: false
    });
    observeGoals();
  };
})();
