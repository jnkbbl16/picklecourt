// Auto-hide toast messages
document.addEventListener('DOMContentLoaded', function() {
  const toasts = document.querySelectorAll('.toast');
  toasts.forEach(function(toast) {
    setTimeout(function() {
      toast.style.animation = 'fadeOut 0.4s ease forwards';
      setTimeout(function() {
        toast.remove();
      }, 400);
    }, 4000);
  });
});

function closeToast(btn) {
  const toast = btn.closest('.toast');
  toast.style.animation = 'fadeOut 0.4s ease forwards';
  setTimeout(function() { toast.remove(); }, 400);
}

// Auto-refresh courts every 30 seconds
function setupAutoRefresh() {
  const refreshInterval = document.querySelector('[data-auto-refresh]');
  if (refreshInterval) {
    setTimeout(function() {
      location.reload();
    }, 30000);
  }
}
document.addEventListener('DOMContentLoaded', setupAutoRefresh);
