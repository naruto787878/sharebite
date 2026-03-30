/**
 * ShareBite — Main JavaScript
 */

// ── Confirm dialogs ──────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {

  // Auto-hide alerts after 5s
  document.querySelectorAll('.alert[data-auto-dismiss]').forEach(el => {
    setTimeout(() => {
      const alert = bootstrap.Alert.getOrCreateInstance(el);
      if (alert) alert.close();
    }, 5000);
  });

  // Image preview on file input
  document.querySelectorAll('input[type="file"][accept*="image"]').forEach(input => {
    input.addEventListener('change', function () {
      const file = this.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = e => {
        let preview = this.parentElement.querySelector('.img-preview');
        if (!preview) {
          preview = document.createElement('img');
          preview.className = 'img-preview mt-2';
          preview.style.cssText = 'max-height:160px;border-radius:12px;object-fit:cover;';
          this.parentElement.appendChild(preview);
        }
        preview.src = e.target.result;
      };
      reader.readAsDataURL(file);
    });
  });

  // Tooltip init
  document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(el => {
    new bootstrap.Tooltip(el);
  });

  // Smooth scroll for anchor links
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
      const target = document.querySelector(this.getAttribute('href'));
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: 'smooth' });
      }
    });
  });

});

// ── Geolocation helper ───────────────────────────────────────────────────────
function detectLocation() {
  const statusEl = document.getElementById('gps-status');
  if (!navigator.geolocation) {
    if (statusEl) statusEl.textContent = '⚠️ Geolocation not supported in this browser.';
    return;
  }
  if (statusEl) statusEl.textContent = '📡 Detecting location...';

  navigator.geolocation.getCurrentPosition(
    pos => {
      const latInput = document.querySelector('input[name="latitude"]');
      const lngInput = document.querySelector('input[name="longitude"]');
      if (latInput) latInput.value = pos.coords.latitude.toFixed(6);
      if (lngInput) lngInput.value = pos.coords.longitude.toFixed(6);
      if (statusEl) statusEl.textContent = `✅ Detected: ${pos.coords.latitude.toFixed(4)}, ${pos.coords.longitude.toFixed(4)}`;
    },
    err => {
      if (statusEl) statusEl.textContent = `❌ Error: ${err.message}. Enter coordinates manually.`;
    },
    { enableHighAccuracy: true, timeout: 10000 }
  );
}

// ── Donation status color helper ─────────────────────────────────────────────
function getStatusColor(status) {
  const colors = {
    pending: '#856404',
    accepted: '#0c5460',
    picked: '#004085',
    completed: '#155724',
    expired: '#721c24',
    cancelled: '#383d41',
  };
  return colors[status] || '#333';
}
