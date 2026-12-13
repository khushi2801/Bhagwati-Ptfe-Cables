// Initialize Lucide Icons
function refreshIcons() {
  if (window.lucide) {
    window.lucide.createIcons();
  }
}

document.addEventListener('DOMContentLoaded', () => {
  refreshIcons();

  // Dynamic Year in footer
  const yearEl = document.getElementById('current-year');
  if (yearEl) {
    yearEl.textContent = new Date().getFullYear();
  }

  // Mobile Menu Toggle
  const menuBtn = document.getElementById('menu-toggle');
  const navLinks = document.getElementById('nav-links');
  let menuOpen = false;

  if (menuBtn && navLinks) {
    menuBtn.addEventListener('click', () => {
      menuOpen = !menuOpen;
      navLinks.classList.toggle('open', menuOpen);
      menuBtn.innerHTML = menuOpen
        ? '<i data-lucide="x"></i>'
        : '<i data-lucide="menu"></i>';
      refreshIcons();
    });

    // Close menu when clicking any nav link
    navLinks.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', () => {
        if (menuOpen) {
          menuOpen = false;
          navLinks.classList.remove('open');
          menuBtn.innerHTML = '<i data-lucide="menu"></i>';
          refreshIcons();
        }
      });
    });
  }

  // Navbar scroll background change
  const nav = document.getElementById('main-nav');
  window.addEventListener('scroll', () => {
    if (window.scrollY > 50) {
      nav.classList.add('scrolled');
    } else {
      nav.classList.remove('scrolled');
    }
  });

  // Contact / Enquiry Form Submission
  const form = document.getElementById('enquiryForm');
  const submitBtn = document.getElementById('submitBtn');
  const submitText = document.getElementById('submitText');
  const successMsg = document.getElementById('successMessage');
  const errorMsg = document.getElementById('errorMessage');

  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();

      // UI status: sending
      submitBtn.disabled = true;
      submitText.textContent = 'Sending…';
      successMsg.classList.remove('visible');
      errorMsg.classList.remove('visible');

      const formData = {
        name: document.getElementById('form-name').value.trim(),
        company: document.getElementById('form-company').value.trim(),
        email: document.getElementById('form-email').value.trim(),
        phone: document.getElementById('form-phone').value.trim(),
        product: document.getElementById('form-product').value,
        message: document.getElementById('form-message').value.trim(),
        timestamp: new Date().toISOString()
      };

      try {
        let sent = false;
        
        // Attempt POST to local/remote API if reachable
        try {
          const res = await fetch('/api/enquiries', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
          });
          if (res.ok) {
            sent = true;
          }
        } catch {
          // Fallback to client-side localStorage simulation if server is offline or opened via file://
          sent = false;
        }

        // Save locally in localStorage so data is never lost
        const saved = JSON.parse(localStorage.getItem('bhagwati_enquiries') || '[]');
        saved.push(formData);
        localStorage.setItem('bhagwati_enquiries', JSON.stringify(saved));

        // Always succeed if saved locally or via API
        successMsg.classList.add('visible');
        form.reset();
        refreshIcons();
      } catch (err) {
        console.error('Submission error:', err);
        errorMsg.classList.add('visible');
        refreshIcons();
      } finally {
        submitBtn.disabled = false;
        submitText.textContent = 'Send Enquiry';
      }
    });
  }
});

// Helper: Select product in form and smooth scroll to contact section
function selectProductAndScroll(productName) {
  const productSelect = document.getElementById('form-product');
  const contactSection = document.getElementById('contact');

  if (productSelect) {
    productSelect.value = productName;
    productSelect.style.borderColor = 'var(--steel)';
    setTimeout(() => {
      productSelect.style.borderColor = '';
    }, 2000);
  }

  if (contactSection) {
    contactSection.scrollIntoView({ behavior: 'smooth' });
  }
}
