# Gmail sender on Render Free

The `gmail_api` Laravel mail transport uses Google's HTTPS OAuth and Gmail APIs.
It retains the app's existing email templates and mail calls. Gmail app passwords
and SMTP settings do not authorize this transport. No new Composer SDK is needed.
Mocked tests are not evidence of real inbox delivery.

## 1. Create Google's OAuth client

1. Open https://console.cloud.google.com/ and create/select a project for MISEREQ.
2. In **APIs & Services > Library**, enable **Gmail API**.
3. Configure **Google Auth Platform** (OAuth consent screen). Set the app name
   and support/developer email. For a personal @gmail.com sender choose External.
4. If the app is in Testing, add your sender Gmail account under Test users.
5. Under **Data Access**, request only `https://www.googleapis.com/auth/gmail.send`.
6. Create an OAuth client of type **Web application**. Add this exact authorized
   redirect URI for Google's OAuth Playground:
   `https://developers.google.com/oauthplayground`
7. Keep the client ID and client secret private. Do not commit/download them
   into the project or paste them in a chat.

Google labels and navigation can change; the required items are the enabled
Gmail API, configured audience, send scope, OAuth client, and matching redirect.

## 2. Authorize only the sending account

1. Open https://developers.google.com/oauthplayground/.
2. Open its settings and enable **Use your own OAuth credentials**. Enter the
   OAuth client ID and secret created above. Use offline access and a consent
   prompt so Google returns a refresh token.
3. In Step 1 enter `https://www.googleapis.com/auth/gmail.send` and authorize it.
4. Sign in as the Gmail account that MISEREQ should send from. Review Google's
   consent screen. Stop and resolve unexpected permissions or account-policy
   blocks; do not grant mailbox read/delete access.
5. In Step 2 exchange the authorization code for tokens. Keep the **refresh
   token**, not the short-lived access token. Enter it directly in Render.

External OAuth apps in **Testing** normally receive refresh tokens that expire
after seven days for Gmail scopes. Testing is adequate for initial validation,
not unattended long-term delivery. Review Google's publishing/verification and
personal-use requirements before operating continuously; publishing alone does
not constitute Google verification. Sender account quotas and restrictions apply.

## 3. Set Render Environment

Replace MAIL_MAILER=array with the following settings:

```dotenv
MAIL_MAILER=gmail_api
MAIL_FROM_ADDRESS=YOUR_SENDER@gmail.com
MAIL_FROM_NAME="MIS Service Request System"
GMAIL_CLIENT_ID=YOUR_GOOGLE_OAUTH_CLIENT_ID
GMAIL_CLIENT_SECRET=YOUR_GOOGLE_OAUTH_CLIENT_SECRET
GMAIL_REFRESH_TOKEN=YOUR_GOOGLE_REFRESH_TOKEN
```

MAIL_FROM_ADDRESS must be the authorized Gmail mailbox (or a valid configured
send-as alias). The token authorizes the sending account, not each recipient.
Remove unused Gmail SMTP credentials from Render. Retain other application and
database settings. Save and redeploy. MAIL_PASSWORD is not used by gmail_api.

## 4. Verify actual delivery

Use a controlled test account/mailbox you own, trigger the existing verification
or password-reset flow, and check both the sender's Sent folder and recipient's
Inbox/Spam. A successful API response means Google accepted the message; it is
not a guarantee that the receiving inbox accepted it. Then verify service-request
and admin notification workflows, including failure handling.

No test email is sent automatically by a deployment. Do not publish tokens in
logs. The transport emits sanitized HTTP status errors and does not automatically
retry message sends after ambiguous failures, to reduce duplicate emails.

If OAuth refresh fails, check client/token pairing, testing expiry, and revoked
consent. Reauthorize if needed. If Gmail rejects a send, review scope, enabled
API, sender address and quotas. Do not switch to array/log to claim delivery.

This does not establish a background worker or solve unrelated PDF/upload memory
limits. With QUEUE_CONNECTION=sync the API calls still run during web requests.

References:
- https://developers.google.com/workspace/gmail/api/guides/sending
- https://developers.google.com/identity/protocols/oauth2/web-server#offline
- https://developers.google.com/identity/protocols/oauth2#expiration
