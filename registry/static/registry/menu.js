(() => {
  const menu = document.querySelector('.ideal-sidebar');
  const backdrop = document.querySelector('.menu-backdrop');
  const toggle = document.querySelector('.menu-toggle');
  if (!menu || !backdrop || !toggle) return;
  function setOpen(open) {
    menu.classList.toggle('is-open', open);
    backdrop.classList.toggle('is-open', open);
    menu.setAttribute('aria-hidden', String(!open));
    toggle.setAttribute('aria-expanded', String(open));
  }
  toggle.addEventListener('click', () => setOpen(!menu.classList.contains('is-open')));
  backdrop.addEventListener('click', () => { setOpen(false); toggle.focus(); });
  document.addEventListener('keydown', event => { if (event.key === 'Escape' && menu.classList.contains('is-open')) { setOpen(false); toggle.focus(); } });
  menu.querySelectorAll('.menu-section-title').forEach(button => button.addEventListener('click', () => {
    const section = button.closest('.menu-section');
    const opening = !section.classList.contains('is-expanded');
    menu.querySelectorAll('.menu-section').forEach(other => {
      other.classList.remove('is-expanded');
      other.querySelector('.menu-section-title').setAttribute('aria-expanded', 'false');
      other.querySelector('.ideal-submenu').inert = true;
    });
    if (opening) {
      section.classList.add('is-expanded');
      button.setAttribute('aria-expanded', 'true');
      section.querySelector('.ideal-submenu').inert = false;
    }
  }));
  menu.querySelectorAll('.menu-section:not(.is-expanded) .ideal-submenu').forEach(submenu => { submenu.inert = true; });
})();
