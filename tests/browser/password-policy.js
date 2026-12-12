const { chromium, firefox, webkit } = require('playwright');
const AxeBuilder = require('@axe-core/playwright').default;
const fs = require('fs');

const base = process.env.PASSWORD_QA_BASE_URL || 'http://127.0.0.1:8017';
const corpus = JSON.parse(fs.readFileSync('storage/app/password-policy-corpus.json', 'utf8'));
const results = [];
const output = 'storage/app/password-policy-20261211-browser.json';
const check = (condition, message) => { if (!condition) throw new Error(message); };

(async () => {
    for (const [name, engine] of Object.entries({ chromium, firefox, webkit })) {
        const browser = await engine.launch({ headless: true });
        const row = { engine: name, passed: false, parityCases: 0 };
        results.push(row);
        try {
            const context = await browser.newContext({ viewport: { width: 1440, height: 1000 } });
            const page = await context.newPage();
            const errors = [];
            page.on('pageerror', error => errors.push(error.message));
            await page.goto(base + '/register', { waitUntil: 'networkidle' });
            const password = page.locator('#password');
            const confirmation = page.locator('#password_confirmation');
            check(await password.getAttribute('minlength') === '8', 'Wrong HTML minimum');
            check(await password.getAttribute('data-password-state') === 'neutral', 'Empty password is not neutral');
            check(await confirmation.getAttribute('data-password-state') === 'neutral', 'Empty confirmation is not neutral');
            for (const sample of corpus) {
                await password.fill(sample.password);
                const state = await password.getAttribute('data-password-state');
                const expectedState = sample.password === '' ? 'neutral' : sample.expected ? 'valid' : 'invalid';
                check(state === expectedState && sample.expected === sample.serverValid, 'PHP/browser mismatch: ' + sample.name);
                row.parityCases++;
            }

            await password.fill('Abcd12!x');
            check(await password.evaluate(input => getComputedStyle(input).outlineWidth) === '2px', 'Password keyboard focus indicator missing');
            await confirmation.fill('Abcd12!x');
            check(await confirmation.getAttribute('data-password-state') === 'valid', 'Matching confirmation not green');
            await password.fill('Abcd12!y');
            check(await confirmation.getAttribute('data-password-state') === 'invalid', 'Confirmation did not react to main password edit');
            await confirmation.fill('Abcd12!y');
            check(await confirmation.getAttribute('data-password-state') === 'valid', 'Updated match not green');
            await password.fill('abcd12!y');
            check(await confirmation.getAttribute('data-password-state') === 'invalid', 'Weak password left confirmation green');
            await password.evaluate(input => {
                input.value = 'Abcd12!y';
                input.dispatchEvent(new InputEvent('input', { bubbles: true, inputType: 'insertFromPaste' }));
            });
            check(await password.getAttribute('data-password-state') === 'valid', 'Paste event not evaluated');
            await confirmation.evaluate(input => {
                input.value = 'Abcd12!y';
                input.dispatchEvent(new Event('change', { bubbles: true }));
            });
            check(await confirmation.getAttribute('data-password-state') === 'valid', 'Autofill/change event not evaluated');
            await page.locator('[data-password-toggle="password"]').click();
            check(await password.getAttribute('type') === 'text', 'Show password toggle broken');
            await page.locator('[data-password-toggle="password"]').click();
            await password.fill(''); await confirmation.fill('');
            check(await password.getAttribute('data-password-state') === 'neutral' && await confirmation.getAttribute('data-password-state') === 'neutral', 'Cleared fields not neutral');

            await page.getByLabel('First name').fill('Password');
            await page.getByLabel('Last name').fill('Browser QA');
            await page.getByLabel('Office / Department').selectOption('Management Information System');
            const stamp = `${Date.now()}_${name}`;
            await page.getByLabel('Email address').fill(`password_${stamp}@example.test`);
            await page.getByLabel('Username', { exact: true }).fill(`password_${stamp}`);
            await password.fill('Abcd1!x'); await confirmation.fill('Abcd1!x');
            await page.waitForFunction(() => getComputedStyle(document.getElementById('password')).borderColor === 'rgb(165, 34, 24)');
            const invalidColor = await password.evaluate(input => getComputedStyle(input).borderColor);
            let submissions = 0;
            page.on('request', request => { if (request.method() === 'POST' && new URL(request.url()).pathname === '/register') submissions++; });
            await page.getByRole('button', { name: 'Create my account' }).click();
            check(submissions === 0, 'Weak password was submitted by the browser');
            check(!await page.getByRole('button', { name: 'Create my account' }).isDisabled(), 'Invalid form left the submit button disabled');

            row.layouts = [];
            for (const width of [1440, 390]) {
                await page.setViewportSize({ width, height: width === 390 ? 844 : 1000 });
                await password.fill('Abcd1!x'); await confirmation.fill('Abcd1!x');
                await page.waitForFunction(() => getComputedStyle(document.getElementById('password')).borderColor === 'rgb(165, 34, 24)');
                if (name === 'chromium') await page.screenshot({ path: `storage/app/password-policy-invalid-${width}.png`, fullPage: true });
                await password.fill('Abcd12!x'); await confirmation.fill('Abcd12!x');
                await page.waitForFunction(() => getComputedStyle(document.getElementById('password')).borderColor === 'rgb(23, 98, 59)');
                const validColor = await password.evaluate(input => getComputedStyle(input).borderColor);
                check(invalidColor !== validColor, 'Valid and invalid colors are identical');
                check(validColor === 'rgb(23, 98, 59)' && invalidColor === 'rgb(165, 34, 24)', 'Expected green/red borders not rendered');
                const layout = await page.evaluate(() => ({ width: innerWidth, scrollWidth: Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) }));
                check(layout.scrollWidth <= width + 1, 'Horizontal overflow');
                row.layouts.push(layout);
                if (name === 'chromium') await page.screenshot({ path: `storage/app/password-policy-valid-${width}.png`, fullPage: true });
            }
            if (name === 'chromium') {
                const audit = await new AxeBuilder({ page }).analyze();
                row.accessibilityViolations = audit.violations.map(item => ({ id: item.id, impact: item.impact, targets: item.nodes.map(node => node.target) }));
                check(audit.violations.length === 0, 'Accessibility violations found');
            }
            await page.getByRole('button', { name: 'Create my account' }).click();
            await page.waitForURL('**/verify-email');
            check(submissions === 1, 'Expected one successful registration submission');
            check(errors.length === 0, 'JavaScript exception: ' + errors.join('; '));
            row.registration = '8-character password accepted';

            if (name === 'chromium') {
                const noJs = await browser.newContext({ javaScriptEnabled: false });
                const noJsPage = await noJs.newPage();
                await noJsPage.goto(base + '/register', { waitUntil: 'domcontentloaded' });
                const token = await noJsPage.locator('input[name="_token"]').inputValue();
                const response = await noJs.request.post(base + '/register', {
                    headers: { Accept: 'application/json' },
                    form: { _token: token, first_name: 'NoJS', last_name: 'QA', office: 'Management Information System', email: `nojs_${Date.now()}@example.test`, username: `nojs_${Date.now()}`, password: 'abcd12!x', password_confirmation: 'abcd12!x' },
                });
                check(response.status() === 422 && (await response.json()).errors.password, 'Server accepted weak password without JavaScript');
                row.noJavaScript = 'Server rejected missing-uppercase password with HTTP 422';
                await noJs.close();

                const legacy = await browser.newContext(); const login = await legacy.newPage();
                await login.goto(base + '/login', { waitUntil: 'domcontentloaded' });
                await login.getByLabel(/Username or email/i).fill('password_legacy_20261211');
                await login.getByLabel('Password', { exact: true }).fill('LegacyPass1!');
                await login.getByRole('button', { name: /Sign in/i }).click();
                await login.waitForURL('**/dashboard');
                row.existingPassword = 'Existing 12-character password still signs in';
                await legacy.close();
            }
            await context.close();
            row.passed = true;
        } catch (error) {
            row.error = error.message;
            process.exitCode = 1;
        } finally {
            fs.writeFileSync(output, JSON.stringify(results, null, 2));
            await browser.close();
        }
    }
    console.log(JSON.stringify(results, null, 2));
})().catch(error => { console.error(error); process.exitCode = 1; });
