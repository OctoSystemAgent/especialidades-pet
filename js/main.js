(function () {
  'use strict';

  const navbar   = document.getElementById('navbar');
  const menuBtn  = document.getElementById('menuBtn');
  const navLinks = document.getElementById('navLinks');

  // ---------- Navbar scroll ----------
  function onScroll() {
    if (window.scrollY > 50) {
      navbar.classList.add('scrolled');
    } else {
      navbar.classList.remove('scrolled');
    }
    highlightActiveSection();
  }

  window.addEventListener('scroll', onScroll, { passive: true });

  // ---------- Mobile menu ----------
  menuBtn.addEventListener('click', function () {
    const open = navLinks.classList.toggle('open');
    menuBtn.classList.toggle('open', open);
    menuBtn.setAttribute('aria-expanded', open);
  });

  navLinks.querySelectorAll('a').forEach(function (link) {
    link.addEventListener('click', function () {
      navLinks.classList.remove('open');
      menuBtn.classList.remove('open');
      menuBtn.setAttribute('aria-expanded', false);
    });
  });

  // ---------- Active nav link on scroll ----------
  const sections = document.querySelectorAll('section[id]');
  const navItems = document.querySelectorAll('.nav-links li a:not(.btn-nav-cta)');

  function highlightActiveSection() {
    let current = '';
    sections.forEach(function (sec) {
      if (window.scrollY >= sec.offsetTop - 120) {
        current = sec.getAttribute('id');
      }
    });
    navItems.forEach(function (link) {
      link.classList.toggle('active', link.getAttribute('href') === '#' + current);
    });
  }

  // ---------- Fade-in on scroll (Intersection Observer) ----------
  const fadeEls = document.querySelectorAll('.fade-in');

  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('visible');
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: '0px 0px -40px 0px' }
    );
    fadeEls.forEach(function (el) { observer.observe(el); });
  } else {
    fadeEls.forEach(function (el) { el.classList.add('visible'); });
  }

  // ---------- Animated number counter ----------
  function animateCounter(el, target, duration) {
    var start = 0;
    var startTime = null;

    function step(timestamp) {
      if (!startTime) startTime = timestamp;
      var progress = Math.min((timestamp - startTime) / duration, 1);
      var eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
      el.textContent = Math.floor(eased * target);
      if (progress < 1) requestAnimationFrame(step);
      else el.textContent = target;
    }
    requestAnimationFrame(step);
  }

  var countersTriggered = false;

  function initCounters() {
    if (countersTriggered) return;
    var counterEls = document.querySelectorAll('.stat-number[data-target]');
    if (!counterEls.length) return;

    var firstCounter = counterEls[0];
    var rect = firstCounter.getBoundingClientRect();
    if (rect.top < window.innerHeight) {
      countersTriggered = true;
      counterEls.forEach(function (el, i) {
        setTimeout(function () {
          animateCounter(el, parseInt(el.dataset.target, 10), 1400);
        }, i * 180);
      });
    }
  }

  window.addEventListener('scroll', initCounters, { passive: true });
  initCounters();

})();
