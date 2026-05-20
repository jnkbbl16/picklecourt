
function customConfirm(message, triggerEl = null) {
  return new Promise((resolve) => {
    const overlay = document.createElement('div');
    overlay.className = 'confirm-overlay';
    overlay.setAttribute('role', 'dialog');
    overlay.setAttribute('aria-modal', 'true');

    overlay.innerHTML = `
      <div class="confirm-modal">
        <div class="confirm-icon">
          <i class="ph ph-warning"></i>
        </div>
        <p class="confirm-message">${message}</p>
        <div class="confirm-actions">
          <button class="btn btn-outline btn-sm" data-action="cancel">No, keep it</button>
          <button class="btn btn-danger btn-sm"  data-action="ok">Yes, cancel it</button>
        </div>
      </div>
    `;

    document.body.appendChild(overlay);
    
    requestAnimationFrame(() => overlay.classList.add('confirm-overlay--visible'));

    overlay.querySelector('[data-action="ok"]').focus();

    function close(result) {
      overlay.classList.remove('confirm-overlay--visible');
      overlay.addEventListener('transitionend', () => overlay.remove(), { once: true });
      triggerEl?.focus();
      resolve(result);
    }

    overlay.addEventListener('click', (e) => {
      const action = e.target.closest('[data-action]')?.dataset.action;
      if (action === 'ok')      close(true);
      if (action === 'cancel')  close(false);
      if (e.target === overlay) close(false); 
    });

    overlay.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') close(false);
    });
  });
}


document.addEventListener('click', async (e) => {
  const link = e.target.closest('a.confirm-action');
  if (!link) return;

  e.preventDefault();
  const message = link.dataset.confirm ?? 'Are you sure?';
  const confirmed = await customConfirm(message, link);
  if (confirmed) window.location.href = link.href;
});