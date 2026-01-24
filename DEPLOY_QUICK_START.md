# 🚀 Quick Deployment Guide

## ⚠️ NETLIFY IS NOT SUPPORTED

**Netlify cannot run this Flask application.** Use Render, Railway, or Fly.io instead.

## 🎯 Easiest Deployment: Render.com (3 Minutes)

### Step-by-Step

**1. Push to GitHub** (if not already)
```bash
git add .
git commit -m "Ready for deployment"
git push origin main
```

**2. Create Render Account**
- Go to: https://render.com
- Click "Get Started for Free"
- Sign in with GitHub

**3. Create New Web Service**
- Click "New +" → "Web Service"
- Connect your GitHub repository
- Select: `AI-Accuracy-Audit-Agent`

**4. Configuration** (Auto-filled from `render.yaml`)
```
Name: ai-accuracy-audit
Environment: Python 3
Branch: main
Build Command: pip install -r requirements.txt
Start Command: gunicorn -w 4 -b 0.0.0.0:$PORT web.app:app
```

**5. Add Environment Variables**
Click "Advanced" → "Add Environment Variable"
```
ANTHROPIC_API_KEY = sk-ant-your-key-here
OPENAI_API_KEY = sk-your-key-here
SECRET_KEY = (click "Generate")
```

**6. Add Persistent Disk**
Scroll to "Disks" → "Add Disk"
```
Name: audit-data
Mount Path: /opt/render/project/src/data
Size: 1 GB (Free)
```

**7. Deploy**
- Click "Create Web Service"
- Wait 2-3 minutes for build
- Done! 🎉

**Your app is now live at:** `https://your-app.onrender.com`

---

## 🎮 Alternative: Railway (5 Minutes)

### Using Web Interface

**1. Create Account**
- Go to: https://railway.app
- Sign in with GitHub

**2. New Project**
- Click "New Project"
- Select "Deploy from GitHub repo"
- Choose your repository

**3. Add Variables**
- Click on service → "Variables"
- Add:
  ```
  ANTHROPIC_API_KEY=sk-ant-...
  OPENAI_API_KEY=sk-...
  SECRET_KEY=<random-string>
  ```

**4. Deploy**
- Railway auto-detects Python
- Builds and deploys automatically
- Done!

**Your app is live at:** `https://your-app.up.railway.app`

### Using CLI (Faster)

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Deploy
cd AI-Accuracy-Audit-Agent
railway init
railway up

# Add variables
railway variables set ANTHROPIC_API_KEY=sk-ant-...
railway variables set OPENAI_API_KEY=sk-...
railway variables set SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
```

---

## 🌐 Alternative: Fly.io (10 Minutes)

### Setup

**1. Install Fly CLI**

Windows:
```powershell
iwr https://fly.io/install.ps1 -useb | iex
```

Mac/Linux:
```bash
curl -L https://fly.io/install.sh | sh
```

**2. Sign Up/Login**
```bash
fly auth signup
# or
fly auth login
```

**3. Launch App**
```bash
cd AI-Accuracy-Audit-Agent
fly launch

# Answer prompts:
# App name: ai-accuracy-audit (or your choice)
# Region: Choose closest to you
# PostgreSQL: No
# Redis: No
```

**4. Create Storage Volume**
```bash
fly volumes create audit_data --size 1 --region <your-region>
```

**5. Set Secrets**
```bash
fly secrets set ANTHROPIC_API_KEY=sk-ant-...
fly secrets set OPENAI_API_KEY=sk-...
fly secrets set SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
```

**6. Deploy**
```bash
fly deploy
```

**Your app is live at:** `https://your-app.fly.dev`

---

## 🐳 Using Docker Locally

**Test before deploying:**

```bash
# Build
docker build -t ai-accuracy-audit .

# Run
docker run -p 5000:5000 \
  -e ANTHROPIC_API_KEY=sk-ant-... \
  -e OPENAI_API_KEY=sk-... \
  -e SECRET_KEY=your-secret \
  -v $(pwd)/data:/app/data \
  ai-accuracy-audit

# Open http://localhost:5000
```

---

## 🔧 Configuration Files

We've included deployment configs for multiple platforms:

| File | Platform | Status |
|------|----------|--------|
| `render.yaml` | Render | ✅ Recommended |
| `railway.json` | Railway | ✅ Recommended |
| `fly.toml` | Fly.io | ✅ Recommended |
| `Dockerfile` | Docker/Any | ✅ Works |
| `Procfile` | Heroku/Generic | ✅ Works |
| `vercel.json` | Vercel | ⚠️ Limited |

---

## 📊 Platform Comparison

### Render.com
- ✅ **FREE** tier available
- ✅ Easiest setup
- ✅ Auto-deploy from GitHub
- ⚠️ Sleeps after 15 min inactivity (free tier)
- 🎯 **Best for: Getting started**

### Railway
- ✅ **$5 FREE** credit/month
- ✅ Modern interface
- ✅ No sleep mode
- ⚠️ Limited free tier
- 🎯 **Best for: Development/demos**

### Fly.io
- ✅ **FREE** tier (3GB storage)
- ✅ Global edge deployment
- ✅ Best performance
- ⚠️ Slightly more complex setup
- 🎯 **Best for: Production**

---

## ⚡ Troubleshooting

### Build Fails
**Check:**
- All dependencies in `requirements.txt`
- Python version (3.10+)
- Environment variables set

**Fix:**
```bash
# Locally test:
pip install -r requirements.txt
python web/app.py
```

### App Crashes on Startup
**Check logs:**
```bash
# Render
render logs tail

# Railway
railway logs

# Fly.io
fly logs
```

**Common issues:**
- Missing environment variables
- Wrong start command
- Database path issues

### Database Not Persisting
**Solution:**
- Verify persistent disk/volume configured
- Check mount path matches code
- Ensure write permissions

### Can't Login
**Fix admin password:**
Edit `web/app.py`:
```python
DEMO_USERS = {
    'admin': generate_password_hash('your-new-password')
}
```
Then redeploy.

---

## 🔐 Before Going Live

### 1. Change Secret Key
```bash
python -c "import secrets; print(secrets.token_hex(32))"
# Use output as SECRET_KEY
```

### 2. Update Admin Password
In `web/app.py`:
```python
DEMO_USERS = {
    'admin': generate_password_hash('NEW_SECURE_PASSWORD')
}
```

### 3. Set Environment Variables
```bash
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
SECRET_KEY=<your-secret-key>
```

### 4. Enable HTTPS
All recommended platforms provide automatic HTTPS.

---

## 🎉 Success!

After deployment:

1. **Visit your URL**
   ```
   https://your-app.render.com
   https://your-app.up.railway.app
   https://your-app.fly.dev
   ```

2. **Login**
   ```
   Username: admin
   Password: admin123 (or what you changed it to)
   ```

3. **Create First Audit**
   - Click "New Audit"
   - Fill out form
   - Watch it run!

4. **Share with Clients**
   - Give them the URL
   - Create accounts for them (future feature)
   - Let them view their audits

---

## 📚 Full Documentation

See `DEPLOYMENT.md` for:
- Detailed platform comparisons
- Advanced configurations
- Custom domain setup
- Production security
- Monitoring and scaling

---

## ❓ Still Stuck?

1. **Check logs** on your platform
2. **Read error messages** carefully
3. **Test locally first** with Docker
4. **Check environment variables** are set
5. **Verify persistent storage** is configured

**Most common issue:** Missing environment variables! Make sure all API keys are set.

---

## 🚀 Quick Commands Reference

### Render
```bash
# Push to GitHub, Render auto-deploys
git push origin main
```

### Railway
```bash
railway up                    # Deploy
railway logs                  # View logs
railway variables             # Manage env vars
```

### Fly.io
```bash
fly deploy                    # Deploy
fly logs                      # View logs
fly secrets list              # List secrets
fly scale count 1             # Scale instances
```

### Docker
```bash
docker build -t ai-audit .    # Build
docker run -p 5000:5000 ...   # Run
docker logs <container-id>    # Logs
```

---

**Ready to deploy?** Start with Render - it's the easiest!

1. Push to GitHub
2. Go to Render.com
3. Connect repo
4. Add environment variables
5. Deploy!

Done in 3 minutes! 🎉
