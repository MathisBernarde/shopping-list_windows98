document.addEventListener('DOMContentLoaded', () => {
    // Password Strength Indicator
    const passInput = document.getElementById('register-password');
    const strengthDiv = document.querySelector('#password-strength div');
    if (passInput && strengthDiv) {
        passInput.addEventListener('input', () => {
            const val = passInput.value;
            let strength = 0;
            if (val.length >= 8) strength += 25;
            if (val.match(/[a-z]+/)) strength += 25;
            if (val.match(/[A-Z]+/)) strength += 25;
            if (val.match(/[0-9]+/)) strength += 25;
            
            strengthDiv.style.width = strength + '%';
            if (strength <= 25) strengthDiv.style.backgroundColor = 'red';
            else if (strength <= 50) strengthDiv.style.backgroundColor = 'orange';
            else if (strength <= 75) strengthDiv.style.backgroundColor = 'yellow';
            else strengthDiv.style.backgroundColor = 'green';
        });
    }

    // Tabs
    const tabs = document.querySelectorAll('.tab');
    const tabContents = document.querySelectorAll('.tab-content');
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            tab.classList.add('active');
            document.getElementById(tab.dataset.target).classList.add('active');
        });
    });

    // Confirm deletes
    const deleteForms = document.querySelectorAll('.delete-form');
    deleteForms.forEach(form => {
        form.addEventListener('submit', (e) => {
            if (!confirm('Are you sure you want to delete this?')) {
                e.preventDefault();
            }
        });
    });

    // Item creation client-side validation
    const newItemForm = document.getElementById('new-item-form');
    if (newItemForm) {
        newItemForm.addEventListener('submit', (e) => {
            const nameInput = document.getElementById('item-name');
            if (!nameInput.value.trim()) {
                e.preventDefault();
                alert('Item name is required.');
                nameInput.focus();
            }
        });
    }

    // Checkbox auto-submit
    const toggleForms = document.querySelectorAll('.toggle-form');
    toggleForms.forEach(form => {
        const checkbox = form.querySelector('input[type="checkbox"]');
        checkbox.addEventListener('change', () => {
            form.submit();
        });
    });
});
