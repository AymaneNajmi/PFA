# Port SecOps — prototype

This project is a Django prototype for managing port containers with basic
security hardening and an example CI pipeline for SAST/DAST.

Quick start (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser  # optional
python manage.py runserver
```

Security notes:
- Inputs are validated and sanitized in `conteneurs/forms.py` and `conteneurs/serializers.py`.
- `portsecops/middleware.py` contains a heuristic SQL injection detector.
- CI includes Bandit (SAST) and an OWASP ZAP example (DAST) in `.github/workflows/ci.yml`.

This is a prototype: for production hardening, remove DEBUG=True, move secrets to env,
enable HTTPS/HSTS, use a WAF/reverse-proxy, and run thorough SAST/DAST against a staging URL.
