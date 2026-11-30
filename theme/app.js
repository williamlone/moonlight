(function () {
  'use strict';

  var root = document.documentElement;

  var themeButton = document.querySelector('.theme-toggle');
  if (themeButton) {
    themeButton.addEventListener('click', function () {
      var next = root.dataset.theme === 'dark' ? 'light' : 'dark';
      root.dataset.theme = next;
      try { localStorage.setItem('moonlight-theme', next); } catch (e) {}
    });
  }

  var navButton = document.querySelector('.nav-toggle');
  var nav = document.getElementById('primary-nav');
  if (navButton && nav) {
    navButton.addEventListener('click', function () {
      var open = nav.classList.toggle('is-open');
      navButton.setAttribute('aria-expanded', open ? 'true' : 'false');
      navButton.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    });
    nav.addEventListener('click', function (event) {
      if (event.target.closest('a')) {
        nav.classList.remove('is-open');
        navButton.setAttribute('aria-expanded', 'false');
        navButton.setAttribute('aria-label', 'Open menu');
      }
    });
  }

  document.querySelectorAll('#site-search form').forEach(function (form) {
    form.addEventListener('submit', function () {
      var prefix = form.dataset.sitePrefix;
      var input = form.querySelector('input[type="search"]');
      if (prefix && input && input.value.indexOf('site:') === -1) {
        input.value = prefix + ' ' + input.value;
      }
    });
  });
})();
