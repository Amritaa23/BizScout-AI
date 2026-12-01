# Deploying BizScout AI (GitHub + cPanel subdomains)

GitHub only stores the code. It does not run Python. The code runs on your cPanel hosting, which pulls it from GitHub.

Two subdomains are used (change the names if you prefer):

| Subdomain | Purpose |
|---|---|
| `bizscout.amritaarl.com` | React frontend (static files) |
| `bizscout-api.amritaarl.com` | FastAPI backend (cPanel Python App) |

If you pick other names, update `frontend/.env.production` (`VITE_API_URL`) and the `CORS_ORIGINS` value below.

## 1. Put the code on GitHub (Windows PowerShell or CMD)

Create an empty repository on github.com first (no README, no .gitignore). Then:

```powershell
cd C:\Users\Amritaa\Downloads\BizScout-AI
git init
git add .
git commit -m "BizScout AI"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/BizScout-AI.git
git push -u origin main
```

`.gitignore` already keeps `.env`, `*.db`, `node_modules` and `venv` out of GitHub. Never commit a real `.env`.

## 2. Create the subdomains (cPanel > Domains)

Create both subdomains. In cPanel > SSL/TLS Status, run AutoSSL so both get HTTPS.

## 3. Backend on `bizscout-api.amritaarl.com`

1. cPanel > **Git Version Control** > Create > clone URL `https://github.com/YOUR-USERNAME/BizScout-AI.git` (repository must be public, or add a deploy key). Repository path: `repositories/BizScout-AI`.
2. cPanel > **Setup Python App** > Create Application:
   - Python version: the highest available. It must be **3.10 or newer** (pandas, NumPy and scikit-learn need it). 3.13 is not required.
   - Application root: `repositories/BizScout-AI/backend`
   - Application URL: `bizscout-api.amritaarl.com`
   - Application startup file: `passenger_wsgi.py`
   - Application entry point: `application`
3. Under Configuration files add `requirements.txt` and click **Run Pip Install**.
4. Add environment variables:

   | Name | Value |
   |---|---|
   | `SECRET_KEY` | a long random string (32+ characters) |
   | `CORS_ORIGINS` | `https://bizscout.amritaarl.com` |
   | `ADMIN_EMAIL` | your admin e-mail |
   | `ADMIN_PASSWORD` | a strong password (do not keep the default) |
   | `SEED_SAMPLE_DATA` | `true` for demo data, `false` for an empty directory |

5. Click **Restart**. Open `https://bizscout-api.amritaarl.com/api/health`. It should show `{"status":"ok"}`. API docs are at `/docs`.

The SQLite file `bizscout.db` is created inside the application root, outside the public web folders.

## 4. Frontend on `bizscout.amritaarl.com`

On your computer:

```powershell
cd C:\Users\Amritaa\Downloads\BizScout-AI\frontend
npm install
npm run build
```

Upload everything inside `frontend\dist` (including the hidden `.htaccess` file) into the subdomain's folder using cPanel File Manager (turn on "Show Hidden Files"). Open `https://bizscout.amritaarl.com`.

## 5. Updating later

1. `git add . ; git commit -m "update" ; git push`
2. cPanel > Git Version Control > **Update from Remote**.
3. Setup Python App > **Restart** (and Run Pip Install if requirements changed).
4. If the frontend changed: `npm run build` again and re-upload `dist`.

## Troubleshooting

| Problem | Fix |
|---|---|
| Pip install fails or is killed | Shared hosting memory limit. Ask Bigrock support to raise it, or host the backend on Render and keep the frontend on cPanel (set `VITE_API_URL` to the Render URL). |
| 500 error / blank API | Open `stderr.log` in the application root, or check the app's log in Setup Python App. |
| Browser shows a CORS error | `CORS_ORIGINS` must exactly match the frontend address, with `https://` and no trailing slash. Restart the app after changing it. |
| Refreshing a page gives 404 | The `.htaccess` file was not uploaded to the frontend folder. |
| Login works locally but not online | The frontend was built without `.env.production`; rebuild and re-upload. |
