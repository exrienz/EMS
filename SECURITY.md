# Security Policy

## Security Overview

This Evidence Management System implements enterprise-grade security practices to protect sensitive evidence data and user information.

## Security Features

### 1. Authentication & Authorization

#### JWT-Based Authentication
- **Access Tokens**: 15-minute expiration
- **Refresh Tokens**: 7-day expiration, HttpOnly cookies
- **Token Rotation**: New refresh token issued on each refresh
- **Algorithm**: HS256 (HMAC with SHA-256)

#### Role-Based Access Control (RBAC)
- **Admin (role=1)**: Full system access, user management
- **Engineer (role=2)**: Create projects, upload evidence
- **Auditor (role=3)**: Read-only access to all evidence
- **Guest (role=4)**: No access until approved

#### Password Security
- **Hashing**: Bcrypt with automatic salt
- **Min Length**: 8 characters
- **Max Length**: 72 bytes (bcrypt limit)
- **No Plain Text**: Passwords never stored in plain text

### 2. Data Protection

#### Evidence File Security
- **Access Control**: JWT-protected download endpoints only
- **No Direct URLs**: Files referenced by token, not path
- **Filename Obfuscation**: UUID-based filenames prevent enumeration
- **File Type Validation**: Only PDF, PNG, JPG, JPEG allowed
- **Size Limits**: 20MB per file, 5 files per upload

#### Database Security
- **SQL Injection Protection**: SQLAlchemy ORM (parameterized queries)
- **Connection Pooling**: Async connection management
- **Cascade Deletes**: Foreign key constraints with ON DELETE CASCADE
- **Indexes**: Optimized queries on sensitive columns

### 3. Network Security

#### HTTPS/SSL
- **Production**: Secure cookies (secure=True) require HTTPS
- **Development**: Insecure cookies (secure=False) for localhost
- **Environment-Based**: Automatic based on ENVIRONMENT setting

#### CORS Configuration
- **Restricted Origins**: Configurable allow list (no wildcards in production)
- **Credentials**: Allowed for authenticated requests
- **Methods**: Limited to GET, POST, PUT, PATCH, DELETE
- **Default**: localhost:8000, localhost:3000

#### Cookie Security
- **HttpOnly**: Prevents JavaScript access to refresh tokens
- **SameSite=Lax**: CSRF protection
- **Secure Flag**: HTTPS-only in production
- **Max Age**: 7 days for refresh tokens

### 4. SSO Security

#### OAuth 2.0 Implementation
- **Providers**: Google, OKTA
- **Authorization Code Flow**: Most secure OAuth flow
- **State Parameter**: CSRF protection during OAuth flow
- **Token Validation**: Server-side validation of OAuth tokens
- **Email Verification**: Required from OAuth providers

#### SSO User Creation
- **Auto-Provisioning**: New users created on first SSO login
- **Admin Approval Required**: Default Guest role, admin must approve
- **Random Passwords**: Generated for SSO-only accounts
- **Email Matching**: Prevents duplicate accounts

### 5. API Security

#### Rate Limiting
⚠️ **Not Currently Implemented** - Recommended for production:
```python
# Future enhancement
from slowapi import Limiter
# Rate limit: 100 requests per minute per IP
```

#### Input Validation
- **Pydantic Schemas**: All API inputs validated
- **Email Validation**: RFC-compliant email format checking
- **Type Safety**: Strong typing throughout codebase
- **Max Lengths**: Database constraints prevent overflow

#### Error Handling
- **Generic Messages**: No sensitive data in error responses
- **Logging**: Detailed logs server-side only
- **Status Codes**: Proper HTTP status codes (401, 403, etc.)

---

## Security Configuration

### Required Environment Variables

```bash
# CRITICAL: Strong secret key (generate with secrets.token_hex(32))
SECRET_KEY=<64-character-hex-string>

# Database credentials
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/dbname

# Production settings
ENVIRONMENT=production
DEBUG=false

# CORS origins (replace with your domain)
CORS_ORIGINS=https://ems.yourdomain.com
```

### Generating Secure Keys

```bash
# Generate SECRET_KEY
python3 -c "import secrets; print(secrets.token_hex(32))"

# Generate database password
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

---

## Deployment Security Checklist

### Before Deploying to Production:

- [ ] **Change SECRET_KEY** - Generate new secret key, never use development key
- [ ] **Update DATABASE_URL** - Use production database with strong password
- [ ] **Set ENVIRONMENT=production** - Enables secure cookies
- [ ] **Disable DEBUG** - Set DEBUG=false
- [ ] **Configure CORS** - Replace localhost with actual domain
- [ ] **Enable HTTPS** - Obtain SSL certificate (Let's Encrypt, etc.)
- [ ] **Secure .env File** - Never commit to git (in .gitignore)
- [ ] **Update SSO Redirect URIs** - Use production domain in OAuth apps
- [ ] **Review File Permissions** - Ensure evidence directory has correct permissions
- [ ] **Setup Backups** - Regular database and file backups
- [ ] **Enable Logging** - Centralized logging for security events
- [ ] **Firewall Rules** - Restrict database access to application server only
- [ ] **Update Dependencies** - Run `pip install --upgrade` regularly

### Production Environment Variables:

```bash
# Example production .env
ENVIRONMENT=production
DEBUG=false
SECRET_KEY=<production-secret-key>
DATABASE_URL=postgresql+asyncpg://ems_user:strong_password@db.internal:5432/ems_prod
CORS_ORIGINS=https://ems.company.com
SSO_REDIRECT_URI_GOOGLE=https://ems.company.com/api/auth/google/callback
SSO_REDIRECT_URI_OKTA=https://ems.company.com/api/auth/okta/callback
```

---

## Known Security Limitations

### 1. Rate Limiting
**Status**: Not implemented
**Risk**: API abuse, brute force attacks
**Mitigation**: Implement rate limiting middleware or use reverse proxy (nginx) rate limiting

### 2. Email Verification
**Status**: Not required for registration
**Risk**: Fake email registrations
**Mitigation**: Admin approval required for all new users

### 3. Password Complexity
**Status**: Only minimum length enforced
**Risk**: Weak passwords
**Mitigation**: Consider adding complexity requirements (uppercase, numbers, symbols)

### 4. Account Lockout
**Status**: Not implemented
**Risk**: Brute force password attacks
**Mitigation**: Implement login attempt tracking and temporary lockout

### 5. Audit Logging
**Status**: Basic logging only
**Risk**: Limited forensic capabilities
**Mitigation**: Implement comprehensive audit trail for sensitive operations

---

## Security Best Practices

### For Administrators:

1. **Regular Audits**
   - Review user list monthly
   - Revoke access for inactive users
   - Monitor failed login attempts

2. **Access Management**
   - Approve new users promptly
   - Assign minimum required role
   - Remove test accounts

3. **Evidence Management**
   - Implement retention policies
   - Regular evidence backups
   - Secure deletion procedures

### For Developers:

1. **Code Security**
   - Never commit .env files
   - Use environment variables for secrets
   - Review dependencies for vulnerabilities
   - Keep dependencies updated

2. **Database Security**
   - Use parameterized queries (ORM)
   - Avoid raw SQL
   - Implement proper indexes
   - Regular backups

3. **API Development**
   - Validate all inputs
   - Return generic error messages
   - Log security events
   - Test authorization logic

---

## Reporting Security Issues

If you discover a security vulnerability, please follow responsible disclosure:

1. **Do NOT** open a public GitHub issue
2. Email security contact privately: [your-email@company.com]
3. Include:
   - Description of vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

Expected response time: 48 hours
Expected fix timeline: 7-14 days for critical issues

---

## Security Updates

### Version History

**v1.0.0** (Current)
- Initial security implementation
- JWT authentication
- RBAC with 4 roles
- File upload security
- SSO support (Google, OKTA)
- CORS configuration
- Environment-based cookie security

### Future Enhancements

Planned for future releases:
- Rate limiting
- Email verification
- Account lockout
- Comprehensive audit logging
- 2FA/MFA support
- IP whitelisting
- Advanced password policies

---

## Compliance

### Data Protection
- Evidence files stored locally (not cloud)
- No third-party analytics
- SSO optional (can use local auth)
- Admin approval required

### GDPR Considerations
- User data minimal (email only)
- Evidence deletion removes all traces
- Admin can export user data
- User self-service access removal (contact admin)

---

## Security Contact

For security questions or concerns:
- **Security Email**: [security@yourcompany.com]
- **Response Time**: 24-48 hours
- **PGP Key**: [Optional: Include PGP key ID]

---

**Last Updated**: October 2025
**Next Review**: January 2026
**Version**: 1.0.0
