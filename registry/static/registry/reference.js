(() => {
  const button = document.querySelector('.columns-toggle');
  const popup = document.querySelector('.columns-popup');
  const table = document.querySelector('.reference-table');
  if (!button || !popup || !table) return;
  button.addEventListener('click', () => {
    popup.hidden = !popup.hidden;
    button.setAttribute('aria-expanded', String(!popup.hidden));
  });
  popup.addEventListener('change', event => {
    if (!event.target.matches('[data-column]')) return;
    const index = Number(event.target.dataset.column);
    table.querySelectorAll('tr').forEach(row => {
      if (row.children[index] && !row.children[index].hasAttribute('colspan')) row.children[index].hidden = !event.target.checked;
    });
  });
  document.addEventListener('click', event => {
    if (!event.target.closest('.column-control')) {
      popup.hidden = true;
      button.setAttribute('aria-expanded', 'false');
    }
  });
})();
