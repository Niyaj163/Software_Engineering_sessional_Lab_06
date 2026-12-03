// FixTrack Main JavaScript Utilities

document.addEventListener('DOMContentLoaded', function () {
    // Auto-dismiss alert toasts after 5 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 6000);
    });

    // Mark all notifications as read handler
    const markAllReadBtn = document.getElementById('mark-all-read-btn');
    if (markAllReadBtn) {
        markAllReadBtn.addEventListener('click', function (e) {
            e.preventDefault();
            fetch('/api/notifications/read-all', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-Requested-With': 'XMLHttpRequest'
                }
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    const badge = document.querySelector('.notification-badge-count');
                    if (badge) badge.remove();
                    const unreadItems = document.querySelectorAll('.notification-item-unread');
                    unreadItems.forEach(item => item.classList.remove('notification-item-unread'));
                }
            })
            .catch(err => console.error("Error reading notifications:", err));
        });
    }

    // Generic Delete / Action confirmation
    const confirmForms = document.querySelectorAll('form[data-confirm]');
    confirmForms.forEach(form => {
        form.addEventListener('submit', function (e) {
            const message = form.getAttribute('data-confirm') || 'Are you sure you want to proceed?';
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });
});
