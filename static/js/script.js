document.addEventListener('DOMContentLoaded', () => {
  const modal = document.getElementById('transactionModal');
  const editModal = document.getElementById('editModal');
  const openModal = (target) => { target?.classList.add('open'); target?.setAttribute('aria-hidden', 'false'); target?.querySelector('input,select')?.focus(); };
  const closeModal = (target) => { target?.classList.remove('open'); target?.setAttribute('aria-hidden', 'true'); };
  document.querySelectorAll('[data-open-modal]').forEach(button => button.addEventListener('click', () => openModal(modal)));
  document.querySelectorAll('[data-close-modal]').forEach(button => button.addEventListener('click', () => closeModal(button.closest('.modal-backdrop'))));
  [modal, editModal].forEach(target => target?.addEventListener('click', event => { if (event.target === target) closeModal(target); }));
  document.addEventListener('keydown', event => { if (event.key === 'Escape') [modal, editModal].forEach(closeModal); });

  function fillCategories(typeSelect, categorySelect, selected) {
    if (!typeSelect || !categorySelect) return;
    const values = typeSelect.value === 'Income' ? window.financeCategories.income : window.financeCategories.expense;
    categorySelect.replaceChildren(...values.map(value => { const option = document.createElement('option'); option.value = value; option.textContent = value; return option; }));
    if (selected && values.includes(selected)) categorySelect.value = selected;
  }
  const type = document.getElementById('txType'), category = document.getElementById('txCategory');
  fillCategories(type, category);
  type?.addEventListener('change', () => fillCategories(type, category));
  const date = document.getElementById('txDate');
  if (date && !date.value) date.value = new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 10);

  document.querySelectorAll('.edit-transaction').forEach(button => button.addEventListener('click', () => {
    const form = document.getElementById('editForm');
    const kind = document.getElementById('editType');
    kind.value = button.dataset.type;
    fillCategories(kind, document.getElementById('editCategory'), button.dataset.category);
    document.getElementById('editDate').value = button.dataset.date;
    document.getElementById('editAmount').value = button.dataset.amount;
    document.getElementById('editDescription').value = button.dataset.description;
    kind.onchange = () => fillCategories(kind, document.getElementById('editCategory'));
    form.action = `/transactions/${button.dataset.id}/edit`;
    openModal(editModal);
  }));

  document.querySelectorAll('[data-confirm]').forEach(form => form.addEventListener('submit', event => {
    if (!window.confirm(form.dataset.confirm)) event.preventDefault();
    else {
      const button = form.querySelector('button[type="submit"]');
      if (button) button.disabled = true;
    }
  }));
  document.querySelectorAll('form.transaction-form').forEach(form => form.addEventListener('submit', event => {
    const amount = Number(form.querySelector('[name="amount"]')?.value);
    if (!Number.isFinite(amount) || amount <= 0) { event.preventDefault(); window.alert('Enter an amount greater than zero.'); }
    if (form.dataset.submitting === 'true') {
      event.preventDefault();
      return;
    }
    if (event.defaultPrevented) return;
    form.dataset.submitting = 'true';
    const button = form.querySelector('button[type="submit"]');
    if (button) {
      button.disabled = true;
      button.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Saving...';
    }
  }));

  const themeButton = document.getElementById('themeToggle');
  let savedTheme = 'light';
  try { savedTheme = localStorage.getItem('ledgerly-theme') || 'light'; } catch { /* Storage may be disabled by the browser. */ }
  if (savedTheme === 'dark') document.body.classList.add('dark');
  const updateThemeIcon = () => { const icon = themeButton?.querySelector('i'); if (icon) icon.className = document.body.classList.contains('dark') ? 'fa-regular fa-sun' : 'fa-regular fa-moon'; };
  updateThemeIcon();
  themeButton?.addEventListener('click', () => {
    document.body.classList.toggle('dark');
    try { localStorage.setItem('ledgerly-theme', document.body.classList.contains('dark') ? 'dark' : 'light'); } catch { /* Theme still works for this page view. */ }
    updateThemeIcon();
  });

  const sidebar = document.getElementById('sidebar');
  document.getElementById('menuToggle')?.addEventListener('click', () => sidebar?.classList.toggle('open'));
  document.addEventListener('click', event => { if (sidebar?.classList.contains('open') && !sidebar.contains(event.target) && !event.target.closest('#menuToggle')) sidebar.classList.remove('open'); });
  document.querySelectorAll('[data-dismiss-toast]').forEach(button => button.addEventListener('click', () => button.closest('.flash')?.remove()));
  window.setTimeout(() => document.querySelectorAll('.flash').forEach(item => item.remove()), 5000);
});
