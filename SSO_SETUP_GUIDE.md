# SSO Setup Guide - Evidence Management System

This guide explains how to activate and configure Single Sign-On (SSO) with Google and OKTA for the Evidence Management System.

## Overview

The EMS supports OAuth 2.0-based SSO with:
- **Google OAuth** - For organizations using Google Workspace
- **OKTA OAuth** - For organizations using OKTA as their identity provider

When SSO is enabled, users will see "Continue with Google" and "Continue with OKTA" buttons on the login page.

---

## Prerequisites

Before enabling SSO, you need to:

### For Google SSO:
1. Access to [Google Cloud Console](https://console.cloud.google.com/)
2. Admin rights to create OAuth 2.0 credentials
3. A Google Cloud Project (or create a new one)

### For OKTA SSO:
1. OKTA admin account access
2. OKTA domain (e.g., `your-company.okta.com`)
3. Ability to create OAuth applications in OKTA

---

## Google SSO Setup

### Step 1: Create OAuth 2.0 Credentials

1. **Go to Google Cloud Console**:
   - Navigate to https://console.cloud.google.com/
   - Select or create a project

2. **Enable Google+ API**:
   - Go to "APIs & Services" > "Library"
   - Search for "Google+ API"
   - Click "Enable"

3. **Configure OAuth Consent Screen**:
   - Go to "APIs & Services" > "OAuth consent screen"
   - Choose "Internal" (for organization use) or "External"
   - Fill in required fields:
     - App name: `Evidence Management System`
     - User support email: Your email
     - Developer contact: Your email
   - Add scopes: `openid`, `email`, `profile`
   - Save and continue

4. **Create OAuth 2.0 Client**:
   - Go to "APIs & Services" > "Credentials"
   - Click "+ CREATE CREDENTIALS" > "OAuth client ID"
   - Application type: "Web application"
   - Name: `EMS Production` (or your preference)
   - Authorized redirect URIs:
     ```
     http://localhost:8000/api/auth/google/callback  (for local testing)
     https://your-domain.com/api/auth/google/callback  (for production)
     ```
   - Click "Create"

5. **Save Credentials**:
   - Copy the **Client ID** (looks like: `xxx.apps.googleusercontent.com`)
   - Copy the **Client Secret** (looks like: `GOCSPX-xxx`)

### Step 2: Update Environment Variables

Edit your `.env` file:

```bash
# Enable SSO
SSO_ENABLED=true

# Google SSO Configuration
SSO_CLIENT_ID_GOOGLE=your-google-client-id.apps.googleusercontent.com
SSO_CLIENT_SECRET_GOOGLE=GOCSPX-your-google-client-secret
SSO_REDIRECT_URI_GOOGLE=http://localhost:8000/api/auth/google/callback
```

**For Production**: Replace `http://localhost:8000` with your actual domain (e.g., `https://ems.company.com`)

---

## OKTA SSO Setup

### Step 1: Create OKTA Application

1. **Access OKTA Admin Console**:
   - Log into your OKTA admin portal: `https://your-domain.okta.com/admin`

2. **Create New App Integration**:
   - Go to "Applications" > "Applications"
   - Click "Create App Integration"
   - Sign-in method: "OIDC - OpenID Connect"
   - Application type: "Web Application"
   - Click "Next"

3. **Configure Application Settings**:
   - App integration name: `Evidence Management System`
   - Grant type: Check "Authorization Code"
   - Sign-in redirect URIs:
     ```
     http://localhost:8000/api/auth/okta/callback  (for local testing)
     https://your-domain.com/api/auth/okta/callback  (for production)
     ```
   - Sign-out redirect URIs: (optional)
   - Controlled access: Choose appropriate option
   - Click "Save"

4. **Save Credentials**:
   - Copy the **Client ID** (on the "General" tab)
   - Copy the **Client Secret** (click "Show" to reveal)
   - Note your **OKTA Domain** (e.g., `company.okta.com`)

### Step 2: Update Environment Variables

Edit your `.env` file:

```bash
# Enable SSO
SSO_ENABLED=true

# OKTA SSO Configuration
SSO_CLIENT_ID_OKTA=your-okta-client-id
SSO_CLIENT_SECRET_OKTA=your-okta-client-secret
SSO_REDIRECT_URI_OKTA=http://localhost:8000/api/auth/okta/callback
SSO_OKTA_DOMAIN=your-company.okta.com
```

**For Production**: Replace `http://localhost:8000` with your actual domain

---

## Complete .env Configuration Example

Here's a complete example with both Google and OKTA enabled:

```bash
# Database Configuration
DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/ems

# Security
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# SSO Configuration - ENABLE THIS
SSO_ENABLED=true

# Google SSO
SSO_CLIENT_ID_GOOGLE=123456789.apps.googleusercontent.com
SSO_CLIENT_SECRET_GOOGLE=GOCSPX-AbCdEfGhIjKlMnOpQrStUvWx
SSO_REDIRECT_URI_GOOGLE=http://localhost:8000/api/auth/google/callback

# OKTA SSO
SSO_CLIENT_ID_OKTA=0oa1b2c3d4e5f6g7h8i9
SSO_CLIENT_SECRET_OKTA=AbCdEfGhIjKlMnOpQrStUvWxYz1234567890
SSO_REDIRECT_URI_OKTA=http://localhost:8000/api/auth/okta/callback
SSO_OKTA_DOMAIN=company.okta.com

# Application Settings
ENVIRONMENT=development
DEBUG=true
EVIDENCE_DIR=/app/data/evidence
MAX_FILE_SIZE=20971520
MAX_FILES_PER_UPLOAD=5
ALLOWED_FILE_TYPES=pdf,png,jpg,jpeg
```

---

## Deployment

After updating the `.env` file, restart the application:

```bash
# Stop current containers
docker-compose down

# Rebuild and start with new configuration
docker-compose up --build -d

# Verify application started
docker-compose logs app --tail=20
```

You should see in the logs:
```
SSO is enabled
```

---

## Testing SSO

### 1. Access Login Page
Navigate to: `http://localhost:8000/login`

### 2. Verify SSO Buttons
You should now see:
- ✅ "Continue with Google" button
- ✅ "Continue with OKTA" button

### 3. Test Google Login
1. Click "Continue with Google"
2. You'll be redirected to Google's OAuth consent screen
3. Select your Google account
4. Grant permissions
5. You'll be redirected back to the dashboard

### 4. Test OKTA Login
1. Click "Continue with OKTA"
2. You'll be redirected to OKTA's login page
3. Enter your OKTA credentials
4. You'll be redirected back to the dashboard

---

## How SSO Works

### New User Registration via SSO:
1. User clicks "Continue with Google/OKTA"
2. User authenticates with the provider
3. System checks if email exists in database
4. **If new user**:
   - Creates user account with email from SSO
   - Assigns role: **Guest (role=4)** (or Admin if first user)
   - Sets approval status: **Not Approved** (or Approved if first user)
   - **Admin must approve the user** before they can access the system
5. **If existing user**:
   - Logs user in directly (if approved)

### Role Assignment:
- **First user** (via SSO or regular registration): Automatically becomes **Admin (role=1)** and is auto-approved
- **Subsequent users**: Assigned **Guest (role=4)** and require admin approval

---

## Troubleshooting

### SSO Buttons Not Appearing
**Problem**: Login page doesn't show Google/OKTA buttons

**Solution**:
1. Check `.env` file: `SSO_ENABLED=true`
2. Verify credentials are not placeholder values
3. Restart containers: `docker-compose down && docker-compose up --build -d`
4. Check logs: `docker-compose logs app | grep SSO`

### "Google SSO is not enabled" Error
**Problem**: API returns 501 error

**Cause**: Missing or invalid Google credentials

**Solution**:
1. Verify `SSO_CLIENT_ID_GOOGLE` is set and not `your-google-client-id`
2. Verify `SSO_CLIENT_SECRET_GOOGLE` is set
3. Ensure `SSO_ENABLED=true`

### "Redirect URI Mismatch" Error
**Problem**: OAuth provider shows redirect URI error

**Solution**:
1. Ensure redirect URI in `.env` matches exactly what's configured in Google/OKTA
2. Include protocol (`http://` or `https://`)
3. Match port numbers exactly
4. No trailing slashes

**Example**:
```bash
# In .env
SSO_REDIRECT_URI_GOOGLE=http://localhost:8000/api/auth/google/callback

# In Google Cloud Console > Credentials
# Authorized redirect URIs must be exactly:
http://localhost:8000/api/auth/google/callback
```

### User Can't Access After SSO Login
**Problem**: User successfully logs in via SSO but gets "not approved" error

**Cause**: New SSO users need admin approval

**Solution**:
1. Admin logs in to system
2. Navigate to "Users" page
3. Find the new user
4. Click "Approve" to grant access
5. User can now log in

---

## Security Best Practices

### 1. Protect Your Secrets
- ❌ Never commit `.env` file to version control
- ✅ Use `.env.example` as template (already in repo)
- ✅ Store production secrets in environment variables or secret manager

### 2. HTTPS in Production
Update `.env` for production:
```bash
SSO_REDIRECT_URI_GOOGLE=https://ems.company.com/api/auth/google/callback
SSO_REDIRECT_URI_OKTA=https://ems.company.com/api/auth/okta/callback
```

### 3. Restrict OAuth Consent Screen
For Google:
- Use "Internal" user type for Google Workspace organizations
- Limits login to your organization's users only

For OKTA:
- Configure appropriate access controls in OKTA admin
- Use group-based access if available

---

## Disabling SSO

To disable SSO at any time:

1. Edit `.env`:
   ```bash
   SSO_ENABLED=false
   ```

2. Restart application:
   ```bash
   docker-compose restart app
   ```

The Google/OKTA buttons will no longer appear on the login page.

---

## API Endpoints

When SSO is enabled, the following endpoints are available:

### Google SSO:
- `GET /api/auth/google` - Initiate Google login
- `GET /api/auth/google/callback` - Handle Google callback

### OKTA SSO:
- `GET /api/auth/okta` - Initiate OKTA login
- `GET /api/auth/okta/callback` - Handle OKTA callback

### Testing Endpoints:
```bash
# Check if Google SSO is available
curl http://localhost:8000/api/auth/google

# Should return: {"authorization_url": "https://accounts.google.com/...", "state": "..."}
# Or: {"detail": "Google SSO is not enabled"} if disabled
```

---

## Support

For issues or questions:
1. Check application logs: `docker-compose logs app`
2. Verify `.env` configuration
3. Consult OAuth provider documentation:
   - [Google OAuth 2.0](https://developers.google.com/identity/protocols/oauth2)
   - [OKTA OAuth 2.0](https://developer.okta.com/docs/guides/implement-oauth-for-okta/main/)

---

**Last Updated**: October 2025
**Version**: 1.0
