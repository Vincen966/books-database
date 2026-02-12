# Security Policy

## 🔒 Supported Versions

Security updates are provided for the following versions:

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | ✅ Yes             |
| < 1.0   | ❌ No              |

## 🐛 Reporting a Vulnerability

We take security seriously. If you discover a security vulnerability:

### ⚠️ DO NOT
- Open a public GitHub issue
- Disclose publicly before fix

### ✅ DO
1. **Email**: security@project.com
2. **Subject**: `[SECURITY] Brief description`
3. **Include**:
   - Description of vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

### 📋 What to Expect

- **Initial Response**: Within 48 hours
- **Status Update**: Within 7 days
- **Fix Timeline**: Depends on severity
  - Critical: 1-7 days
  - High: 7-14 days
  - Medium: 14-30 days
  - Low: 30-90 days

### 🏆 Recognition

- Security researchers will be credited (with permission)
- Listed in SECURITY.md
- Mentioned in CHANGELOG.md

## 🛡️ Security Measures

### Current Protections

✅ **Input Validation**
- All user inputs sanitized
- SQL injection protection via ORM
- XSS prevention in dashboard

✅ **Dependencies**
- Regular dependency updates
- Automated vulnerability scanning
- Known CVE monitoring

✅ **Data Protection**
- No sensitive data collected
- Database encrypted at rest
- Secure file operations

✅ **Authentication**
- Future feature (v2.0)
- JWT-based tokens planned
- Role-based access control

### Known Limitations

⚠️ **Local Database**
- SQLite file not encrypted by default
- Recommendation: Use file system encryption

⚠️ **No Authentication**
- Dashboard open to localhost
- Recommendation: Use firewall rules

⚠️ **Web Scraping**
- Rate limiting implemented
- Respect robots.txt
- Terms of service compliance

## 🔐 Best Practices

### For Users

```bash
# 1. Use virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate

# 2. Keep dependencies updated
pip install --upgrade -r requirements.txt

# 3. Secure database file
chmod 600 books_database.db  # Linux/macOS

# 4. Use strong passwords (future auth)
# Min 12 characters, mixed case, numbers, symbols
```

### For Developers

```python
# 1. Input validation
from typing import Optional

def safe_query(user_input: str) -> Optional[str]:
    # Sanitize input
    sanitized = user_input.strip()
    # Validate
    if not sanitized or len(sanitized) > 100:
        return None
    return sanitized

# 2. Use parameterized queries (ORM handles this)
# ✅ Good
session.query(Book).filter(Book.title == user_input)

# ❌ Bad (don't do this!)
# session.execute(f"SELECT * FROM books WHERE title = '{user_input}'")

# 3. Environment variables for secrets
import os
SECRET_KEY = os.getenv('SECRET_KEY', 'default-dev-key')

# 4. Error messages without sensitive data
except Exception as e:
    logger.error("Database error", exc_info=True)
    return "An error occurred"  # Don't expose details
```

## 📊 Dependency Security

### Automated Scanning

```bash
# Install security tools
pip install safety bandit

# Check dependencies
safety check

# Scan code
bandit -r .
```

### Update Policy

- Dependencies reviewed monthly
- Critical updates applied immediately
- Minor updates in next release

## 🚨 Incident Response

In case of security incident:

1. **Assess**: Severity and impact
2. **Contain**: Limit exposure
3. **Patch**: Develop and test fix
4. **Deploy**: Release patch version
5. **Communicate**: Notify users
6. **Document**: Post-mortem analysis

## 📞 Contact

- **Security Email**: security@project.com
- **GPG Key**: Available on request
- **Response Time**: 24-48 hours

## 🔄 Updates

This security policy is reviewed quarterly.

**Last Updated**: 2026-02-12

---

**Thank you for helping keep Books Database secure!** 🔒
