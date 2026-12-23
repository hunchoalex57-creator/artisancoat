/* ============================================================
   ARTISAN COAT — main.js
   ============================================================ */

// ── NAV SCROLL EFFECT ────────────────────────────────────────
// Adds .scrolled once the page moves, which turns on the frosted-glass menu.
const nav = document.querySelector('.nav');
const reduceMotion = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
if (nav) {
  const setScrolled = () => nav.classList.toggle('scrolled', window.scrollY > 40);
  window.addEventListener('scroll', setScrolled, { passive: true });
  setScrolled();
}

// ── MOBILE NAV TOGGLE (animated drop-down) ───────────────────
const toggle = document.querySelector('.nav-toggle');
const mobileNav = document.querySelector('.nav-mobile');
if (toggle && mobileNav) {
  const setMenu = open => {
    mobileNav.classList.toggle('open', open);
    toggle.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  };
  toggle.addEventListener('click', () => setMenu(!mobileNav.classList.contains('open')));
  mobileNav.addEventListener('click', e => { if (e.target.closest('a')) setMenu(false); });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && mobileNav.classList.contains('open')) { setMenu(false); toggle.focus(); }
  });
}

// ── ACTIVE NAV LINK ──────────────────────────────────────────
// Compare full paths so "/" and "/index.html" (and "/blog/" and "/blog/index.html") match.
const normPath = p => (p.endsWith('/') ? p + 'index.html' : p);
const currentPath = normPath(window.location.pathname);
document.querySelectorAll('.nav-links a, .nav-mobile a').forEach(link => {
  const href = link.getAttribute('href');
  if (!href || href.startsWith('#') || /^(tel|mailto):/.test(href)) return;
  const url = new URL(href, window.location.href);
  if (url.origin === window.location.origin && !url.hash && normPath(url.pathname) === currentPath) {
    link.classList.add('active');
  }
});


// ── FAQ ACCORDION ────────────────────────────────────────────
// Some pages use .faq-item for plain or <details> FAQs with no .faq-question;
// skip those rather than throw, which would stop the rest of this file.
document.querySelectorAll('.faq-item').forEach(item => {
  const question = item.querySelector('.faq-question');
  if (!question) return;
  question.addEventListener('click', () => {
    const isOpen = item.classList.contains('open');
    document.querySelectorAll('.faq-item.open').forEach(o => o.classList.remove('open'));
    if (!isOpen) item.classList.add('open');
  });
});

// ── WIDE TABLES ──────────────────────────────────────────────
// Price tables can be wider than a phone screen; give each its own sideways
// scroll instead of letting it push the whole page wider.
document.querySelectorAll('table').forEach(table => {
  if (table.parentElement.classList.contains('table-wrap')) return;
  const wrap = document.createElement('div');
  wrap.className = 'table-wrap';
  table.parentNode.insertBefore(wrap, table);
  wrap.appendChild(table);
});

// ── GALLERY FILTER ───────────────────────────────────────────
document.querySelectorAll('.filter-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const filter = btn.dataset.filter;
    document.querySelectorAll('.gallery-item').forEach(item => {
      item.style.display = (filter === 'all' || item.dataset.cat === filter) ? 'block' : 'none';
    });
  });
});

// ── LIGHTBOX ─────────────────────────────────────────────────
const lightbox = document.querySelector('.lightbox');
const lbImg    = lightbox && lightbox.querySelector('img');
const lbClose  = lightbox && lightbox.querySelector('.lightbox-close');

document.querySelectorAll('.gallery-item').forEach(item => {
  item.addEventListener('click', () => {
    if (!lightbox) return;
    const img = item.querySelector('img');
    if (img && img.src) {
      lbImg.src = img.src;
      lbImg.alt = img.alt || '';
      lightbox.classList.add('open');
      document.body.style.overflow = 'hidden';
    }
  });
});

function closeLightbox() {
  if (!lightbox) return;
  lightbox.classList.remove('open');
  document.body.style.overflow = '';
}
if (lbClose) lbClose.addEventListener('click', closeLightbox);
if (lightbox) lightbox.addEventListener('click', e => { if (e.target === lightbox) closeLightbox(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeLightbox(); });

// ── SMOOTH ANCHOR SCROLL ─────────────────────────────────────
// Glides to on-page sections; jumps instantly for visitors who turn motion off.
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
  anchor.addEventListener('click', e => {
    const id = anchor.getAttribute('href');
    if (!id || id.length < 2) return;
    let target = null;
    try { target = document.querySelector(id); } catch (err) { return; }
    if (target) {
      e.preventDefault();
      target.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
      if (history.replaceState) history.replaceState(null, '', id);
    }
  });
});

// ── BACK-TO-TOP BUTTON ───────────────────────────────────────
// Some pages already have one with its own script; add it to the rest.
(function () {
  const build = () => {
  if (document.querySelector('.scroll-top')) return;
  const b = document.createElement('button');
  b.className = 'scroll-top';
  b.type = 'button';
  b.setAttribute('aria-label', 'Back to top');
  b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><polyline points="18 15 12 9 6 15"></polyline></svg>';
  document.body.appendChild(b);
  let ticking = false;
  const update = () => { b.classList.toggle('visible', window.scrollY > 400); ticking = false; };
  window.addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
  b.addEventListener('click', () => window.scrollTo({ top: 0, behavior: reduceMotion ? 'auto' : 'smooth' }));
  update();
  };
  // Wait for the whole page, since some pages put their own button after this script.
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build);
  else build();
})();

// ── LEAD TRACKING (GA4 + Google Ads) ─────────────────────────
(function () {
  var AW_FORM = 'AW-18088436965/3itsCKqS4JscEOXJnrFD';

  var GA4 = 'G-8ZJD5XRK6N';

  function track(name, params) {
    if (typeof gtag !== 'function') return;
    var p = params || {};
    if (!p.send_to) p.send_to = GA4;
    gtag('event', name, p);
  }

  // Stash the lead's own details on submit so enhanced conversions can use
  // them on the redirected success page (instead of scraping the page).
  var form = document.getElementById('estimateForm');
  if (form) {
    form.addEventListener('submit', function () {
      function val(id) {
        var el = document.getElementById(id);
        return el && el.value ? el.value.trim() : '';
      }
      var digits = val('phone').replace(/\D/g, '');
      if (digits.length === 10) digits = '1' + digits;

      var ud = {};
      if (val('email')) ud.email = val('email').toLowerCase();
      if (digits.length === 11) ud.phone_number = '+' + digits;
      if (val('fname') || val('lname') || val('city')) {
        ud.address = {
          first_name: val('fname').toLowerCase(),
          last_name: val('lname').toLowerCase(),
          city: val('city').toLowerCase(),
          region: 'ON',
          country: 'CA'
        };
      }
      try { sessionStorage.setItem('ac_ud', JSON.stringify(ud)); } catch (err) {}
    });
  }

  // Contact-form success (Web3Forms redirects back with ?success=true)
  if (new URLSearchParams(location.search).get('success') === 'true' &&
      !sessionStorage.getItem('ac_lead_sent')) {
    sessionStorage.setItem('ac_lead_sent', '1');

    try {
      var stored = sessionStorage.getItem('ac_ud');
      if (stored && typeof gtag === 'function') {
        gtag('set', 'user_data', JSON.parse(stored));
      }
      sessionStorage.removeItem('ac_ud');
    } catch (err) {}

    track('generate_lead', { method: 'contact_form' });
    track('conversion', { send_to: AW_FORM });
  }

  // Outbound contact clicks
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    var href = a.getAttribute('href') || '';

    if (href.indexOf('tel:') === 0) {
      track('phone_click', { method: 'tel_link', link_url: href });
    } else if (href.indexOf('wa.me') > -1 || href.indexOf('whatsapp') > -1) {
      track('whatsapp_click', { method: 'whatsapp', link_url: href });
    } else if (href.indexOf('mailto:') === 0) {
      track('email_click', { method: 'email' });
    } else if (href.indexOf('calendly.com') > -1) {
      track('booking_click', { method: 'calendly' });
    }
  }, true);

  // Visits that arrive from an AI assistant (ChatGPT, Perplexity, Copilot, Gemini, Claude)
  try {
    var AI_HOSTS = {
      'chatgpt.com': 'chatgpt', 'chat.openai.com': 'chatgpt',
      'perplexity.ai': 'perplexity', 'www.perplexity.ai': 'perplexity',
      'copilot.microsoft.com': 'copilot', 'gemini.google.com': 'gemini',
      'claude.ai': 'claude'
    };
    var refHost = document.referrer ? new URL(document.referrer).hostname : '';
    var aiSrc = AI_HOSTS[refHost] || '';
    var utm = (new URLSearchParams(location.search).get('utm_source') || '').toLowerCase();
    if (!aiSrc && /chatgpt|openai|perplexity|copilot|gemini|claude/.test(utm)) aiSrc = utm;
    if (aiSrc && !sessionStorage.getItem('ac_ai_ref')) {
      sessionStorage.setItem('ac_ai_ref', '1');
      track('ai_referral', { ai_source: aiSrc, landing_page: location.pathname });
    }
  } catch (err) {}
})();

/* ── Scroll reveal + before/after intro sweep ─────────────── */
(function () {
  if (!('IntersectionObserver' in window)) return;
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var sel = '.section-header > *, .service-card, .why-item, .step, .testimonial-card, .faq-item, .area-tag, .ba-tabs, .ba-frame, .calc-band-inner > *, .gallery-item, .stat-box, .blog-card, .post-card, article h2, .about-content > *, .split-row, .blog-teaser-card, details.cr-faq, .cr-guide h2';
  var els = document.querySelectorAll(sel);
  if (!els.length) return;
  document.documentElement.classList.add('ac-anim');
  var groups = new Map();
  els.forEach(function (el) {
    if (el.closest('.hero')) return;
    el.classList.add('rv');
    var p = el.parentNode, i = groups.get(p) || 0;
    groups.set(p, i + 1);
    el.style.setProperty('--d', Math.min(i, 6) * 0.08 + 's');
  });
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) return;
      e.target.classList.add('in');
      io.unobserve(e.target);
      if (e.target.classList.contains('ba-frame')) sweep(e.target);
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
  document.querySelectorAll('.rv').forEach(function (el) { io.observe(el); });
  // anything already on screen or above it shows straight away
  setTimeout(function () {
    document.querySelectorAll('.rv:not(.in)').forEach(function (el) {
      if (el.getBoundingClientRect().top < innerHeight) el.classList.add('in');
    });
  }, 60);
  function sweep(f) {
    var r = f.querySelector('.ba-range'); if (!r) return;
    var set = function (v) { f.style.setProperty('--pos', v + '%'); r.value = v; };
    f.classList.add('ac-sweep');
    var t = [setTimeout(function () { set(85); }, 500),
      setTimeout(function () { set(15); }, 1700),
      setTimeout(function () { set(50); }, 2900),
      setTimeout(function () { f.classList.remove('ac-sweep'); }, 4100)];
    var stop = function () { t.forEach(clearTimeout); f.classList.remove('ac-sweep'); };
    r.addEventListener('pointerdown', stop, { once: true });
    r.addEventListener('keydown', stop, { once: true });
  }
})();

/* ── Before/after pair: slide in when it comes into view ──── */
(function () {
  var d = document.querySelector('.bd-duo');
  if (!d || !('IntersectionObserver' in window)) return;
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { d.classList.add('is-in'); io.disconnect(); } });
  }, { threshold: 0.2 });
  io.observe(d);
})();
