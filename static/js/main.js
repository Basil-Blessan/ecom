// Rockland Spices Client Micro-Interactions & Wishlist Dynamic State
document.addEventListener('DOMContentLoaded', function () {
  // Global search keyboard shortcut (Ctrl/Cmd + K)
  const searchInput = document.getElementById('global-search-input');
  window.addEventListener('keydown', function (e) {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
      if (searchInput) {
        e.preventDefault();
        searchInput.focus();
      }
    }
  });

  // Mobile navigation menu toggle
  const mobileMenuBtn = document.getElementById('mobile-menu-toggle');
  const mobileMenu = document.getElementById('mobile-menu-dropdown');
  if (mobileMenuBtn && mobileMenu) {
    mobileMenuBtn.addEventListener('click', function () {
      mobileMenu.classList.toggle('hidden');
    });
  }

  // Toast Auto-Dismiss
  initToastDismissal();

  // Wishlist AJAX Toggle System
  initWishlistToggle();
});

// Auto-dismiss notification toasts
function initToastDismissal() {
  const toasts = document.querySelectorAll('.toast-alert');
  toasts.forEach(toast => {
    if (!toast.dataset.dismissAttached) {
      toast.dataset.dismissAttached = 'true';
      setTimeout(() => {
        toast.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
        toast.style.opacity = '0';
        toast.style.transform = 'translateY(-6px)';
        setTimeout(() => toast.remove(), 450);
      }, 4000);
    }
  });
}

// Display dynamic toast notification on AJAX action
function showToastNotification(message, type = 'success') {
  let container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'max-w-[1360px] mx-auto px-4 sm:px-6 pt-4 w-full';
    const mainEl = document.querySelector('main');
    if (mainEl && mainEl.parentNode) {
      mainEl.parentNode.insertBefore(container, mainEl);
    } else {
      document.body.prepend(container);
    }
  }

  const toast = document.createElement('div');
  const isSuccess = type === 'success';
  toast.className = `toast-alert mb-2 p-3.5 rounded-lg border text-sm flex items-center justify-between shadow-sm transition-all duration-300 ${
    isSuccess
      ? 'bg-[#EDF7ED] border-[#BFE0C8] text-[#22543D]'
      : 'bg-[#F0F8FA] border-[#C6E2E9] text-[#235A6E]'
  }`;

  const iconName = isSuccess ? 'check_circle' : 'info';
  toast.innerHTML = `
    <div class="flex items-center gap-2.5">
      <span class="material-symbols-outlined text-[20px]">${iconName}</span>
      <span class="font-medium">${message}</span>
    </div>
    <button type="button" class="text-xs opacity-70 hover:opacity-100">&times;</button>
  `;

  toast.querySelector('button').addEventListener('click', () => toast.remove());
  container.appendChild(toast);
  initToastDismissal();
}

// Synchronize all wishlist badges in navbar and menus
function updateWishlistBadges(count) {
  // Primary navbar icon and badge
  const badge = document.getElementById('nav-wishlist-badge');
  const icon = document.getElementById('nav-wishlist-icon');
  if (badge) {
    badge.textContent = count;
    if (count > 0) {
      badge.classList.remove('hidden');
    } else {
      badge.classList.add('hidden');
    }
  }
  if (icon) {
    if (count > 0) {
      icon.textContent = 'favorite';
      icon.classList.add('text-secondary', 'fill-icon');
    } else {
      icon.textContent = 'favorite_border';
      icon.classList.remove('text-secondary', 'fill-icon');
    }
  }

  // Dropdown & mobile counters
  document.querySelectorAll('.dropdown-wishlist-count, .mobile-wishlist-count').forEach(el => {
    el.textContent = count;
  });
}

// Smooth asynchronous Wishlist toggler
function initWishlistToggle() {
  document.addEventListener('click', function (e) {
    const toggleBtn = e.target.closest('[data-wishlist-toggle]');
    if (!toggleBtn) return;

    // Ignore middle/ctrl clicks for new tabs
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;

    e.preventDefault();
    const url = toggleBtn.getAttribute('href');
    if (!url) return;

    // Trigger immediate micro-interaction pulse on clicked heart icon
    const icon = toggleBtn.querySelector('.material-symbols-outlined');
    if (icon) {
      icon.classList.remove('wishlist-heart-pop');
      void icon.offsetWidth; // re-flow to restart animation
      icon.classList.add('wishlist-heart-pop');
    }

    fetch(url, {
      method: 'GET',
      headers: {
        'X-Requested-With': 'XMLHttpRequest',
        'Accept': 'application/json'
      }
    })
    .then(res => {
      if (res.status === 401 || res.redirected) {
        window.location.href = '/login/?next=' + encodeURIComponent(window.location.pathname);
        return null;
      }
      return res.json();
    })
    .then(data => {
      if (!data) return;

      if (!data.success && data.login_required) {
        window.location.href = data.redirect_url || '/login/';
        return;
      }

      if (!data.success) return;

      const isInWishlist = data.is_in_wishlist;
      const productId = data.product_id;
      const allMatchingBtns = document.querySelectorAll(`[data-wishlist-toggle][data-product-id="${productId}"]`);

      allMatchingBtns.forEach(btn => {
        const btnIcon = btn.querySelector('.material-symbols-outlined');
        const isDetailBtn = btn.classList.contains('detail-wishlist-btn');

        if (isInWishlist) {
          btn.setAttribute('title', 'Remove from Wishlist');
          if (isDetailBtn) {
            btn.classList.remove('border-outline-variant', 'bg-white', 'text-primary');
            btn.classList.add('border-red-300', 'bg-red-50', 'text-red-600', 'shadow-sm');
          } else {
            btn.classList.remove('bg-white/90', 'backdrop-blur', 'text-primary');
            btn.classList.add('bg-white', 'text-red-600', 'shadow-md', 'ring-1', 'ring-red-200/50');
          }
          if (btnIcon) {
            btnIcon.textContent = 'favorite';
            btnIcon.classList.add('fill-icon', 'text-red-600');
          }
        } else {
          btn.setAttribute('title', isDetailBtn ? 'Bookmark to Wishlist' : 'Save to Wishlist');
          if (isDetailBtn) {
            btn.classList.remove('border-red-300', 'bg-red-50', 'text-red-600', 'shadow-sm');
            btn.classList.add('border-outline-variant', 'bg-white', 'text-primary');
          } else {
            btn.classList.remove('text-red-600', 'shadow-md', 'ring-1', 'ring-red-200/50');
            btn.classList.add('bg-white/90', 'backdrop-blur', 'text-primary');
          }
          if (btnIcon) {
            btnIcon.textContent = 'favorite_border';
            btnIcon.classList.remove('fill-icon', 'text-red-600');
          }
        }
      });

      if (typeof data.wishlist_count !== 'undefined') {
        updateWishlistBadges(data.wishlist_count);
      }

      if (data.message) {
        showToastNotification(data.message, isInWishlist ? 'success' : 'info');
      }
    })
    .catch(err => {
      console.warn('Wishlist AJAX failed, falling back to direct navigation:', err);
      window.location.href = url;
    });
  });
}
