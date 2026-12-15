(() => {
  const body = document.body;
  const get = selector => document.querySelector(selector);
  const header = get('.reader-header');
  const theme = get('#theme');
  const font = get('#font');
  const menu = get('#menu');
  const sidebar = get('.sidebar');
  const query = get('#query');
  const results = get('#results');
  const status = get('#status');
  const search = get('#search');
  const dialog = query?.closest('dialog');
  const scheme = matchMedia('(prefers-color-scheme: dark)');

  const read = key => { try { return localStorage.getItem(key); } catch { return null; } };
  const save = (key, value) => { try { localStorage.setItem(key, value); } catch {} };
  let savedTheme = read('course-theme');
  const appliedTheme = () => savedTheme === 'dark' || (savedTheme !== 'light' && scheme.matches);
  const setTheme = () => {
    body.classList.toggle('dark', savedTheme === 'dark');
    body.classList.toggle('reader-light', savedTheme === 'light');
    theme?.setAttribute('aria-pressed', String(appliedTheme()));
  };
  setTheme();
  scheme.addEventListener?.('change', setTheme);
  theme?.addEventListener('click', () => {
    savedTheme = appliedTheme() ? 'light' : 'dark';
    setTheme();
    save('course-theme', savedTheme);
  });

  const savedSize = read('course-size');
  if (/^(17|19|21)px$/.test(savedSize || '')) body.style.setProperty('--size', savedSize);
  font?.addEventListener('click', () => {
    const n = parseInt(body.style.getPropertyValue('--size') || '17', 10);
    const size = (n >= 21 ? 17 : n + 2) + 'px';
    body.style.setProperty('--size', size);
    save('course-size', size);
  });

  const setMenu = open => {
    body.classList.toggle('menu', open);
    menu?.setAttribute('aria-expanded', String(open));
  };
  if (menu && sidebar) {
    if (!sidebar.id) sidebar.id = 'reader-sidebar';
    menu.setAttribute('aria-controls', sidebar.id);
    menu.addEventListener('click', () => setMenu(!body.classList.contains('menu')));
    get('main')?.addEventListener('click', () => setMenu(false));
    sidebar.addEventListener('click', e => { if (e.target.closest('a')) setMenu(false); });
    matchMedia('(max-width: 1160px)').addEventListener?.('change', () => setMenu(false));
  }

  const showSearch = () => {
    if (!dialog || dialog.open || typeof dialog.showModal !== 'function') return;
    setMenu(false);
    dialog.showModal();
    query.focus();
  };
  search?.addEventListener('click', showSearch);
  dialog?.querySelector('#close')?.addEventListener('click', () => dialog.close());
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && body.classList.contains('menu')) {
      setMenu(false);
      menu?.focus();
    }
    if (e.key === '/' && !e.metaKey && !e.ctrlKey && !e.altKey && dialog &&
        !document.querySelector('dialog[open]') &&
        !document.activeElement?.matches('input,textarea,select,[contenteditable]')) {
      e.preventDefault();
      showSearch();
    }
  });
  query?.addEventListener('input', () => {
    if (!results || !status) return;
    results.replaceChildren();
    const needle = query.value.trim().toLowerCase();
    if (!needle) {
      status.textContent = '输入关键词';
      return;
    }
    const found = (window.COURSE_SEARCH || []).filter(item =>
      (item.title + ' ' + item.text).toLowerCase().includes(needle)).slice(0, 60);
    status.textContent = found.length ? '找到 ' + found.length + ' 项' : '没有匹配结果';
    for (const item of found) {
      const a = document.createElement('a');
      a.href = item.url;
      a.addEventListener('click', () => dialog.close());
      a.textContent = item.title;
      const small = document.createElement('small');
      const start = Math.max(0, item.text.toLowerCase().indexOf(needle) - 35);
      small.textContent = item.text.slice(start, start + 170);
      a.append(small);
      results.append(a);
    }
  });

  body.classList.add('reader-ready');
  if (header) {
    const measure = () => {
      const top = parseFloat(getComputedStyle(header).top) || 0;
      body.style.setProperty('--reader-top', Math.ceil(header.offsetHeight + top + 8) + 'px');
    };
    measure();
    if (typeof ResizeObserver === 'function') new ResizeObserver(measure).observe(header);
    else window.addEventListener('resize', measure, {passive: true});
  }
  if (body.dataset.kind === '正文') save('course-last-' + body.dataset.course, location.href);
})();
