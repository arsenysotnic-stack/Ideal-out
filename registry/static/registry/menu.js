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
  menu.querySelectorAll('details').forEach(section => section.addEventListener('toggle', () => {
    if (section.open) menu.querySelectorAll('details').forEach(other => { if (other !== section) other.open = false; });
  }));
})();
