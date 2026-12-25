/* CropCare AI — Shared UI navigation, language persistence, mobile drawer, and page helpers */
(() => {
  const page = document.documentElement.dataset.page || '';
  const routesEl = document.getElementById('cropcare-routes');
  const routes = routesEl ? JSON.parse(routesEl.textContent) : {
    language: '/', dashboard: '/dashboard/', assistant: '/assistant/',
    disease: '/disease/', crops: '/crops/', tips: '/tips/',
    history: '/history/', settings: '/settings/', scan: '/scan/',
    login: '/login/', set_language: '/api/language/',
  };

  const LANGS = ['English', 'Telugu', 'Hindi', 'Tamil', 'Kannada'];
  const NATIVE = ['English', 'తెలుగు', 'हिन्दी', 'தமிழ்', 'ಕನ್ನಡ'];
  const go = (p) => { if (routes[p]) location.href = routes[p]; };
  const textOf = (el) => (el?.textContent || '').replace(/\s+/g, ' ').trim();
  const i18n = () => window.CropCareI18n;

  // Language selection landing page cards
  const languageCards = [...document.querySelectorAll('.lang-card, .m-lang-card')];
  if (languageCards.length) {
    const activeLang = i18n()?.getLang() || 'English';
    const initialIdx = Math.max(0, LANGS.indexOf(activeLang));
    if (languageCards[initialIdx] && initialIdx > 0) {
      languageCards[initialIdx].click();
    }
    languageCards.forEach((btn, idx) => {
      btn.addEventListener('click', () => {
        const chosen = LANGS[idx] || 'English';
        i18n()?.setLang(chosen, false);
      });
    });
  }

  // Language selector buttons inside Settings / Mobile History
  const langButtons = [...document.querySelectorAll('.lang-opt')];
  if (langButtons.length) {
    const activeLang = i18n()?.getLang() || 'English';
    langButtons.forEach((btn) => {
      const btnLang = btn.dataset.lang || LANGS[NATIVE.indexOf(textOf(btn))] || 'English';
      const isSelected = btnLang === activeLang;
      btn.classList.toggle('bg-light-green', isSelected);
      btn.classList.toggle('border-2', isSelected);
      btn.classList.toggle('border-primary', isSelected);
      btn.classList.toggle('text-on-light-green', isSelected);
      btn.classList.toggle('bg-white', !isSelected);
      btn.classList.toggle('border', !isSelected);
      btn.classList.toggle('border-outline-variant', !isSelected);

      btn.addEventListener('click', async () => {
        const chosen = btn.dataset.lang || LANGS[NATIVE.indexOf(textOf(btn))] || 'English';
        // Update hidden input inside profile form if present
        const hiddenLang = document.getElementById('profile-language-input');
        if (hiddenLang) hiddenLang.value = chosen;
        await i18n()?.setLang(chosen, true);
      });
    });
  }

  // Mobile navigation drawer (includes Scan Leaf & Sign out cleanly without overlapping bottom nav)
  document.querySelectorAll('button[aria-label="Open menu"]').forEach((menuBtn) => {
    menuBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      let menu = document.getElementById('cc-mobile-menu');
      if (menu) { menu.remove(); return; }

      menu = document.createElement('div');
      menu.id = 'cc-mobile-menu';
      menu.className = 'fixed top-14 right-3 z-50 w-56 bg-warm-cream border border-outline-variant rounded-lg shadow-lg p-3 flex flex-col gap-1';

      const items = [
        ['dashboard', 'Dashboard', 'dashboard'],
        ['assistant', 'AI Assistant', 'forum'],
        ['scan', 'Scan Leaf', 'photo_camera'],
        ['crops', 'My Crops', 'eco'],
        ['tips', 'Crop Health & Farming Tips', 'lightbulb'],
        ['disease', 'Disease Report', 'health_and_safety'],
        ['history', 'History', 'history'],
        ['settings', 'Settings', 'settings'],
      ];
      items.forEach(([key, label, icon]) => {
        const href = routes[key];
        if (!href) return;
        const a = document.createElement('a');
        a.href = href;
        a.className = 'flex items-center gap-2 px-3 py-2 rounded text-on-surface hover:bg-light-green font-label text-label-md';
        a.innerHTML = `<span aria-hidden="true" class="material-symbols-outlined text-title-lg text-primary">${icon}</span><span></span>`;
        a.querySelector('span:last-child').textContent = i18n()?.t(label) || label;
        menu.append(a);
      });

      const logoutForm = document.getElementById('cc-global-logout-form');
      if (logoutForm) {
        const hr = document.createElement('hr');
        hr.className = 'my-1 border-outline-variant';
        menu.append(hr);
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'flex items-center gap-2 px-3 py-2 rounded text-error hover:bg-error-container font-label text-label-md text-left cursor-pointer';
        btn.innerHTML = '<span aria-hidden="true" class="material-symbols-outlined text-title-lg">logout</span><span></span>';
        btn.querySelector('span:last-child').textContent = i18n()?.t('Sign out') || 'Sign out';
        btn.onclick = () => logoutForm.submit();
        menu.append(btn);
      }

      document.body.append(menu);
      const closeHandler = (ev) => {
        if (!menu.contains(ev.target) && ev.target !== menuBtn) {
          menu.remove();
          document.removeEventListener('click', closeHandler);
        }
      };
      setTimeout(() => document.addEventListener('click', closeHandler), 0);
    });
  });

  // Landing page Continue button -> login or dashboard
  if (page === 'language') {
    document.querySelectorAll('footer button').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        location.href = routes.login || '/login/';
      });
    });
  }

  // Generic data-nav buttons across templates
  document.querySelectorAll('[data-cc-go]').forEach((el) => {
    el.addEventListener('click', () => go(el.dataset.ccGo));
  });

  // Disease report TTS Listen button
  document.querySelectorAll('[data-cc-speak-target]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const target = document.querySelector(btn.dataset.ccSpeakTarget);
      if (!target || !window.CropCareVoice) return;
      const statusEl = document.getElementById('disease-voice-status');
      window.CropCareVoice.speakText(target.innerText, { buttonEl: btn, statusEl });
    });
  });

  // Farming Tips crop filter tabs
  const tipTabs = [...document.querySelectorAll('[data-tip-filter]')];
  const tipCards = [...document.querySelectorAll('[data-tip-crop]')];
  if (tipTabs.length && tipCards.length) {
    tipTabs.forEach((tab) => {
      tab.addEventListener('click', () => {
        const filter = tab.dataset.tipFilter;
        tipTabs.forEach((x) => {
          const active = x === tab;
          x.setAttribute('aria-selected', active ? 'true' : 'false');
          x.classList.toggle('bg-primary', active);
          x.classList.toggle('text-on-primary', active);
          x.classList.toggle('text-on-surface-variant', !active);
          x.classList.toggle('hover:bg-light-green', !active);
        });
        tipCards.forEach((card) => {
          const match = filter === 'all' || card.dataset.tipCrop === filter;
          card.style.display = match ? '' : 'none';
        });
      });
    });
  }
})();
