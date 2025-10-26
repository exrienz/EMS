# Pre-Commit Security Checklist

Run this checklist before committing code to git and before pushing to remote.

---

## ✅ Before First Commit

### 1. Verify .gitignore

```bash
# Check .env is ignored
grep "^\.env$" .gitignore
# Expected: .env

# Check data directory is ignored
grep "^data/$" .gitignore
# Expected: data/

# Verify gitignore is working
git check-ignore .env data/
# Expected: .env
#           data/
```

**Status**: [ ] Verified

### 2. Check for Secrets in Code

```bash
# Search for potential secrets
grep -r "password\|secret\|key" app/ --exclude-dir=__pycache__ | grep -E "(=|:)\s*['\"]" | grep -v "\.py:"

# Should only return config.py settings
```

**Status**: [ ] No hardcoded secrets found

### 3. Verify .env.example is Up-to-Date

```bash
# Compare keys in .env and .env.example
diff <(grep -E "^[A-Z_]+=" .env | cut -d= -f1 | sort) <(grep -E "^[A-Z_]+=" .env.example | cut -d= -f1 | sort)

# Should show no differences in key names
```

**Status**: [ ] .env.example is current

### 4. Check File Permissions

```bash
# .env should be private
ls -l .env
# Expected: -rw------- (600)

# Fix if needed
chmod 600 .env
```

**Status**: [ ] File permissions correct

---

## ✅ Before Every Commit

### 1. Lint Python Code

```bash
# Check for syntax errors
python3 -m py_compile app/**/*.py

# Or use flake8 (if installed)
flake8 app/ --max-line-length=120 --exclude=__pycache__
```

**Status**: [ ] No syntax errors

### 2. Verify No Debug Code

```bash
# Check for print statements
grep -r "print(" app/ --include="*.py" | grep -v "# print"

# Check for debugger statements
grep -r "breakpoint()\|pdb.set_trace()\|import pdb" app/ --include="*.py"
```

**Status**: [ ] No debug code

### 3. Check for TODO Comments

```bash
# List all TODOs
grep -r "TODO\|FIXME\|HACK" app/ --include="*.py" -n
```

**Status**: [ ] TODOs documented/resolved

### 4. Verify Docker Build

```bash
# Test build
docker compose build app

# Expected: Successfully built
```

**Status**: [ ] Docker builds successfully

---

## ✅ Before Pushing to Remote

### 1. Run Application Tests

```bash
# Start test environment
docker compose up -d

# Wait for startup
sleep 5

# Test health endpoint
curl http://localhost:8000/api/auth/me
# Expected: {"detail":"Not authenticated"} (401)

# Test login endpoint exists
curl -X POST http://localhost:8000/api/auth/login
# Expected: 422 (validation error - missing fields)
```

**Status**: [ ] Application responds correctly

### 2. Verify Database Migrations

```bash
# Check tables are created
docker compose logs app | grep "Database initialized"
# Expected: Database initialized successfully
```

**Status**: [ ] Database initializes correctly

### 3. Test File Upload

```bash
# Login and test evidence upload (manual test)
# 1. Visit http://localhost:8000
# 2. Register/login
# 3. Create project → product → component
# 4. Upload test evidence file
# 5. Verify file downloads
```

**Status**: [ ] File upload works

### 4. Check Security Headers

```bash
# Test CORS
curl -H "Origin: http://evil.com" http://localhost:8000/api/auth/me -v
# Expected: No CORS headers (blocked)

# Test with allowed origin
curl -H "Origin: http://localhost:8000" http://localhost:8000/api/auth/me -v
# Expected: Access-Control-Allow-Origin: http://localhost:8000
```

**Status**: [ ] CORS configured correctly

### 5. Verify Environment Configuration

```bash
# Check .env.example has all keys
diff <(grep "^[A-Z_]" .env | cut -d= -f1 | sort) <(grep "^[A-Z_]" .env.example | cut -d= -f1 | sort)

# Check no production secrets in .env.example
grep -E "secret|password|key" .env.example | grep -v "your-\|change-this"
# Expected: No matches
```

**Status**: [ ] Environment files correct

---

## ✅ Final Security Check

### 1. Sensitive Files Not Staged

```bash
# Check what's being committed
git status

# Verify these are NOT in the list:
# - .env
# - data/
# - *.log
# - __pycache__/
```

**Status**: [ ] No sensitive files staged

### 2. Review Commit Diff

```bash
# Review what's changed
git diff --cached

# Look for:
# - Passwords or secrets
# - API keys
# - Database credentials
# - Private keys
```

**Status**: [ ] Diff reviewed

### 3. Commit Message Quality

```bash
# Use descriptive commit messages
git commit -m "feat: Add SSO support for Google and OKTA"
# NOT: git commit -m "fixes"

# Follow convention:
# feat: New feature
# fix: Bug fix
# docs: Documentation
# security: Security improvement
# refactor: Code refactoring
```

**Status**: [ ] Meaningful commit message

---

## ✅ Quick Commands

### Initialize Git Repository

```bash
cd /Users/muzaffar.mohamed/MyFolder/vibecoding/ems

# Initialize
git init

# Add remote (replace with your repo)
git remote add origin https://github.com/yourcompany/ems.git

# Stage files
git add .

# Verify no secrets staged
git status

# Commit
git commit -m "feat: Initial commit - Evidence Management System v1.0"

# Push
git push -u origin main
```

### Generate New Secrets (for production)

```bash
# Generate SECRET_KEY
python3 -c "import secrets; print('SECRET_KEY=' + secrets.token_hex(32))"

# Generate database password
python3 -c "import secrets; print('DB_PASSWORD=' + secrets.token_urlsafe(32))"
```

### Verify .env is ignored

```bash
# This should show .env
git check-ignore .env

# This should show nothing (file is ignored)
git status | grep .env
```

---

## 🚨 If Secrets Were Accidentally Committed

If you accidentally commit sensitive data:

### 1. DO NOT push to remote!

### 2. Remove from last commit

```bash
# Undo last commit (keeps changes)
git reset HEAD~1

# Remove sensitive file
git rm --cached .env

# Recommit without sensitive files
git add .
git commit -m "Your commit message"
```

### 3. If already pushed to remote

```bash
# Contact your team lead immediately
# May need to:
# - Force push to remove history
# - Rotate all secrets
# - Review who had access

# Force remove from history (DANGEROUS)
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch .env" \
  --prune-empty --tag-name-filter cat -- --all

# Force push
git push origin --force --all
```

### 4. After secret exposure

- [ ] Immediately generate new SECRET_KEY
- [ ] Change database passwords
- [ ] Rotate SSO credentials
- [ ] Review access logs
- [ ] Notify security team

---

## 📋 Automated Check Script

Create `.git/hooks/pre-commit`:

```bash
#!/bin/bash

echo "Running pre-commit checks..."

# Check for .env file
if git diff --cached --name-only | grep -q "^\.env$"; then
    echo "ERROR: Attempting to commit .env file!"
    echo "Run: git reset HEAD .env"
    exit 1
fi

# Check for secrets in staged files
if git diff --cached | grep -iE "password\s*=\s*['\"]|secret\s*=\s*['\"]|api_key\s*=\s*['\"]"; then
    echo "WARNING: Possible secret found in commit"
    echo "Review your changes carefully"
    read -p "Continue anyway? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo "Pre-commit checks passed ✓"
exit 0
```

Make executable:
```bash
chmod +x .git/hooks/pre-commit
```

---

## ✅ All Checks Passed

When all checkboxes are marked:
- [ ] .gitignore verified
- [ ] No hardcoded secrets
- [ ] .env.example current
- [ ] No debug code
- [ ] Docker builds
- [ ] Application tested
- [ ] Security verified
- [ ] Commit message meaningful

**You are ready to push! 🚀**

---

**Last Updated**: October 2025
