const dialog = document.querySelector('#report-dialog');
document.addEventListener('htmx:afterSwap', event => {
  if (event.detail.target.id === 'report-body') {
    dialog.showModal();
    dialog.scrollTop = 0;
  }
});
dialog.addEventListener('close', () => document.querySelector('#report-body').replaceChildren());
document.addEventListener('submit', event => {
  const message = event.target.dataset.confirm;
  if (message && !window.confirm(message)) event.preventDefault();
});
document.addEventListener('click', async event => {
  const button = event.target.closest('[data-copy]');
  if (!button) return;
  const source = document.getElementById(button.dataset.copy);
  const label = button.textContent;
  try {
    await navigator.clipboard.writeText(source.textContent);
    button.textContent = 'Copied';
  } catch {
    window.getSelection().selectAllChildren(source);
    button.textContent = 'Selected';
  }
  setTimeout(() => {button.textContent = label}, 1600);
});
document.querySelector('#course')?.addEventListener('change', event => {
  event.target.form.requestSubmit();
});
