/* ═══════════════════════════════════════════════════════════════════════════
   IIE.Tremplin — Main JavaScript
   ═══════════════════════════════════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', function() {

    // ─── Navbar scroll effect ─────────────────────────────────────────────
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        window.addEventListener('scroll', function() {
            navbar.classList.toggle('scrolled', window.scrollY > 20);
        });
    }

    // ─── Mobile menu toggle ──────────────────────────────────────────────
    const mobileToggle = document.querySelector('.mobile-toggle');
    const mobileMenu = document.querySelector('.mobile-menu');
    if (mobileToggle && mobileMenu) {
        mobileToggle.addEventListener('click', function() {
            mobileMenu.classList.toggle('active');
            const spans = mobileToggle.querySelectorAll('span');
            if (mobileMenu.classList.contains('active')) {
                spans[0].style.transform = 'rotate(45deg) translate(5px, 5px)';
                spans[1].style.opacity = '0';
                spans[2].style.transform = 'rotate(-45deg) translate(5px, -5px)';
            } else {
                spans[0].style.transform = '';
                spans[1].style.opacity = '';
                spans[2].style.transform = '';
            }
        });
    }

    // ─── Dashboard sidebar toggle (mobile) ───────────────────────────────
    const sidebarToggle = document.querySelector('.sidebar-toggle');
    const dashboardSidebar = document.querySelector('.dashboard-sidebar');
    if (sidebarToggle && dashboardSidebar) {
        sidebarToggle.addEventListener('click', function() {
            dashboardSidebar.classList.toggle('open');
        });
    }

    // ─── Flash messages auto-dismiss ─────────────────────────────────────
    const flashMessages = document.querySelectorAll('.flash-message');
    flashMessages.forEach(function(msg) {
        setTimeout(function() {
            msg.style.animation = 'slideIn 0.3s ease reverse';
            setTimeout(function() { msg.remove(); }, 300);
        }, 5000);

        const closeBtn = msg.querySelector('.flash-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', function() {
                msg.style.animation = 'slideIn 0.3s ease reverse';
                setTimeout(function() { msg.remove(); }, 300);
            });
        }
    });

    // ─── Modal handling ──────────────────────────────────────────────────
    document.querySelectorAll('[data-modal]').forEach(function(trigger) {
        trigger.addEventListener('click', function(e) {
            e.preventDefault();
            const modalId = this.getAttribute('data-modal');
            const modal = document.getElementById(modalId);
            if (modal) modal.classList.add('active');
        });
    });

    document.querySelectorAll('.modal-overlay').forEach(function(overlay) {
        overlay.addEventListener('click', function(e) {
            if (e.target === overlay) overlay.classList.remove('active');
        });
    });

    document.querySelectorAll('.modal-close').forEach(function(btn) {
        btn.addEventListener('click', function() {
            this.closest('.modal-overlay').classList.remove('active');
        });
    });

    // ─── Message read (AJAX) ─────────────────────────────────────────────
    document.querySelectorAll('.read-message').forEach(function(btn) {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const msgId = this.getAttribute('data-id');
            const url = this.getAttribute('data-url');

            fetch(url)
                .then(r => r.json())
                .then(data => {
                    const modal = document.getElementById('messageModal');
                    if (modal) {
                        modal.querySelector('.msg-subject').textContent = data.subject || '(Sans objet)';
                        modal.querySelector('.msg-body').textContent = data.body;
                        modal.querySelector('.msg-sender').textContent = data.sender;
                        modal.querySelector('.msg-date').textContent = data.date;
                        modal.classList.add('active');
                    }
                    // Mark row as read visually
                    const row = btn.closest('tr');
                    if (row) row.classList.remove('unread');
                });
        });
    });

    // ─── Admin: mark contact message as read ─────────────────────────────
    document.querySelectorAll('.mark-read').forEach(function(btn) {
        btn.addEventListener('click', function() {
            const url = this.getAttribute('data-url');
            fetch(url, { method: 'POST' })
                .then(r => r.json())
                .then(() => {
                    const row = btn.closest('tr');
                    if (row) row.style.opacity = '0.6';
                    btn.remove();
                });
        });
    });

    // ─── Smooth scroll for anchor links ──────────────────────────────────
    document.querySelectorAll('a[href^="#"]').forEach(function(link) {
        link.addEventListener('click', function(e) {
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    });

    // ─── Animate on scroll (simple) ──────────────────────────────────────
    const observerOptions = { threshold: 0.1, rootMargin: '0px 0px -50px 0px' };
    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(function(entry) {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    document.querySelectorAll('.card, .category-card, .testimonial-card, .blog-card, .feature-card, .stat-card').forEach(function(el) {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(el);
    });

    // ─── Counter animation ───────────────────────────────────────────────
    function animateCounter(el) {
        const target = parseInt(el.getAttribute('data-count'));
        const suffix = el.getAttribute('data-suffix') || '';
        let current = 0;
        const increment = target / 40;
        const timer = setInterval(function() {
            current += increment;
            if (current >= target) {
                current = target;
                clearInterval(timer);
            }
            el.textContent = Math.floor(current) + suffix;
        }, 30);
    }

    const counterObserver = new IntersectionObserver(function(entries) {
        entries.forEach(function(entry) {
            if (entry.isIntersecting) {
                animateCounter(entry.target);
                counterObserver.unobserve(entry.target);
            }
        });
    }, { threshold: 0.5 });

    document.querySelectorAll('[data-count]').forEach(function(el) {
        counterObserver.observe(el);
    });

});
