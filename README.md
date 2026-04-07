# 📦 Low-Stock-Alert — Email Notification Setup Guide

This guide walks through the complete setup process for enabling **email notifications** in the Low-Stock-Alert automation using a Google account, Gmail API credentials (JSON), and 2-Step Verification.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Step 1 — Create or Prepare a Google Account](#step-1--create-or-prepare-a-google-account)
3. [Step 2 — Enable 2-Step Verification](#step-2--enable-2-step-verification)
4. [Step 3 — Generate an App Password](#step-3--generate-an-app-password)
5. [Step 4 — Enable Gmail API & Create JSON Credentials](#step-4--enable-gmail-api--create-json-credentials)
6. [Step 5 — Download and Place the JSON File](#step-5--download-and-place-the-json-file)
7. [Step 6 — Configure the Automation](#step-6--configure-the-automation)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

- A Google account (dedicated company account recommended)
- Access to [Google Cloud Console](https://console.cloud.google.com/)
- The Low-Stock-Alert project files set up on your machine

---

## Step 1 — Create or Prepare a Google Account

> 💡 **Recommendation:** Use a **dedicated company email** (e.g., `alerts@yourcompany.com`) rather than a personal account for sending automated notifications.

1. Go to [https://accounts.google.com/signup](https://accounts.google.com/signup)
2. Fill in the required details:
   - First Name, Last Name
   - Username (this will be the sender email address)
   - Strong password
3. Complete the phone verification if prompted.
4. Once created, log in to confirm the account is active.

---

## Step 2 — Enable 2-Step Verification

> ⚠️ **This step is mandatory.** Google requires 2-Step Verification to be enabled before you can generate an App Password for automated systems.

1. Go to your Google Account → [https://myaccount.google.com/](https://myaccount.google.com/)
2. Click on **Security** in the left sidebar.
3. Under the **"How you sign in to Google"** section, click **2-Step Verification**.
4. Click **Get Started** and follow the on-screen prompts:
   - Verify your phone number via SMS or the Google Authenticator app.
   - Click **Turn On** to enable it.
5. You will see a confirmation: *"2-Step Verification is ON"*

---

## Step 3 — Generate an App Password

> App Passwords allow the automation script to send emails securely **without using your main account password.**

1. Go back to **Security** → [https://myaccount.google.com/security](https://myaccount.google.com/security)
2. Under **"How you sign in to Google"**, click **App Passwords**.
   - *(This option only appears after 2-Step Verification is enabled.)*
3. In the dropdown:
   - **Select app** → Choose `Mail`
   - **Select device** → Choose `Other (Custom name)` → Type `LowStockAlert`
4. Click **Generate**.
5. Google will display a **16-character password** (e.g., `xxxx xxxx xxxx xxxx`).
6. **Copy this password immediately** — it will not be shown again.
7. Paste it into your project's configuration file (see Step 6).

---

## Step 4 — Enable Gmail API & Create JSON Credentials

> This step is required if the automation uses the **Gmail API** (OAuth2) instead of SMTP directly.

### 4.1 — Create a Google Cloud Project

1. Go to [https://console.cloud.google.com/](https://console.cloud.google.com/)
2. Click on the **project dropdown** at the top → **New Project**.
3. Enter a project name (e.g., `LowStockAlertProject`) and click **Create**.

### 4.2 — Enable the Gmail API

1. In the Cloud Console, go to **APIs & Services** → **Library**.
2. Search for **Gmail API**.
3. Click on it and press **Enable**.

### 4.3 — Create OAuth2 Credentials

1. Go to **APIs & Services** → **Credentials**.
2. Click **+ Create Credentials** → Select **OAuth Client ID**.
3. If prompted, configure the **OAuth Consent Screen** first:
   - User Type: **Internal** (for company use) or **External**
   - Fill in App Name, Support Email, and Developer Email → Click **Save and Continue**
4. Back in Credentials, for Application type select **Desktop App**.
5. Enter a name (e.g., `LowStockAlertClient`) and click **Create**.
6. A dialog will show your **Client ID** and **Client Secret**.
7. Click **Download JSON** — this saves the credentials file.

---

## Step 5 — Download and Place the JSON File

1. The downloaded file will be named something like:  
   `client_secret_XXXXXX.apps.googleusercontent.com.json`

2. **Rename it** to:  
   ```
   credentials.json
   ```

3. **Place it** in the root directory of the Low-Stock-Alert project:
   ```
   LowStockAlert/
   ├── credentials.json       ← Place here
   ├── main.py
   ├── config.py
   └── ...
   ```

> ⚠️ **Security Warning:** Never commit `credentials.json` to Git or share it publicly. Add it to your `.gitignore` file immediately.

```
# .gitignore
credentials.json
token.json
```

---

## Step 6 — Configure the Automation

Open your project's configuration file (e.g., `config.py` or `.env`) and update the following fields:

```python
# config.py

SENDER_EMAIL    = "alerts@yourcompany.com"   # The Google account email
APP_PASSWORD    = "xxxx xxxx xxxx xxxx"       # The 16-character App Password from Step 3
RECEIVER_EMAIL  = "manager@yourcompany.com"  # Who receives the low-stock alerts
SMTP_HOST       = "smtp.gmail.com"
SMTP_PORT       = 587
```

> If using Gmail API (OAuth2), the `credentials.json` file handles authentication automatically — no need for APP_PASSWORD in that case.

---

## Troubleshooting

| Issue | Likely Cause | Fix |
|---|---|---|
| `SMTPAuthenticationError` | App Password incorrect or 2FA not enabled | Re-check Steps 2 & 3 |
| `App Passwords` option not visible | 2-Step Verification not fully enabled | Complete Step 2 first |
| `credentials.json` not found | File placed in wrong directory | Move it to the project root (Step 5) |
| `Access blocked` error in OAuth flow | Consent screen not configured | Complete Step 4.3 OAuth Consent setup |
| Email not received | Wrong receiver email in config | Double-check `RECEIVER_EMAIL` in Step 6 |

---

## 🔒 Security Best Practices

- Use a **dedicated Google account** only for this automation — not a personal or admin account.
- Store `credentials.json` and App Passwords in a **secrets manager** or environment variables in production.
- Rotate App Passwords periodically.
- Restrict Gmail API scope to **send-only** where possible.

---

*For questions or issues, contact your system administrator or the developer who set up the Low-Stock-Alert automation.*
