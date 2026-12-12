(() => {
    'use strict';

    document.querySelectorAll('form[data-password-policy]').forEach((form) => {
        const password = form.querySelector('input[name="password"]');
        const confirmation = form.querySelector('input[name="password_confirmation"]');
        const status = form.querySelector('#password-status');
        const confirmationStatus = form.querySelector('#password-confirmation-status');
        const requirements = JSON.parse(form.dataset.passwordRequirements);
        const checks = requirements.map((rule) => ({
            ...rule,
            expression: rule.pattern ? new RegExp(rule.pattern, 'u') : null,
            item: form.querySelector(`[data-password-rule="${rule.id}"]`),
        }));

        function setState(input, output, state, message) {
            input.dataset.passwordState = state;
            output.dataset.passwordState = state;
            output.textContent = `${state === 'valid' ? '✓ ' : state === 'invalid' ? '× ' : ''}${message}`;
            if (state === 'invalid') input.setAttribute('aria-invalid', 'true');
            else input.removeAttribute('aria-invalid');
        }

        function update() {
            const value = password.value;
            let firstUnmet = null;
            checks.forEach((rule) => {
                let met = rule.minimum !== undefined
                    ? Array.from(value).length >= rule.minimum
                    : rule.expression.test(value);
                if (rule.invert) met = !met;
                if (!met && !firstUnmet) firstUnmet = rule;
                const state = value === '' ? 'neutral' : met ? 'valid' : 'invalid';
                rule.item.dataset.passwordState = state;
                rule.item.querySelector('[data-policy-icon]').textContent = state === 'valid' ? '✓' : state === 'invalid' ? '×' : '—';
                rule.item.querySelector('[data-policy-result]').textContent = value === '' ? 'Not checked.' : met ? 'Met.' : 'Not met.';
            });

            const valid = value !== '' && firstUnmet === null;
            password.setCustomValidity(value && firstUnmet ? firstUnmet.label + '.' : '');
            setState(password, status, value === '' ? 'neutral' : valid ? 'valid' : 'invalid',
                value === '' ? 'Enter a password to check the requirements.'
                    : valid ? 'Meets all password requirements.' : 'Password does not meet all requirements.');

            const repeated = confirmation.value;
            const matches = valid && repeated === value;
            const message = repeated === '' ? 'Repeat your password to check that it matches.'
                : !valid ? 'Enter a password that meets all requirements first.'
                    : matches ? 'Passwords match.' : 'Passwords do not match.';
            confirmation.setCustomValidity(repeated && !matches ? message : '');
            setState(confirmation, confirmationStatus, repeated === '' ? 'neutral' : matches ? 'valid' : 'invalid', message);
        }

        [password, confirmation].forEach((input) => {
            input.addEventListener('input', update);
            input.addEventListener('change', update);
        });
        form.addEventListener('submit', (event) => {
            update();
            if (!form.checkValidity()) {
                event.preventDefault();
                form.reportValidity();
            }
        }, true);
        window.addEventListener('pageshow', update);
        update();
    });
})();
