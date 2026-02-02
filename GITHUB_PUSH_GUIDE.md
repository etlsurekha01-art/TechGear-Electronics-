# How to Push Your TechGear Chatbot to GitHub

## Prerequisites
- GitHub account (create one at https://github.com if you don't have one)
- Git installed on your system (already available on Linux)

## Step-by-Step Instructions

### 1. Create a New Repository on GitHub

1. Go to https://github.com
2. Click the "+" icon in the top right corner
3. Select "New repository"
4. Repository name: `techgear-chatbot` (or any name you prefer)
5. Description: `AI-Powered Customer Support Chatbot for TechGear Electronics`
6. Choose "Public" or "Private"
7. **DO NOT** check "Initialize this repository with a README" (we already have files)
8. Click "Create repository"

### 2. Initialize Git in Your Project (If Not Already Done)

Open terminal and run:

```bash
cd /home/labuser/Customer_support

# Initialize git repository
git init

# Add your GitHub credentials (replace with your info)
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

### 3. Create .gitignore File

This file tells Git which files NOT to upload:

```bash
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Environment variables
.env
.venv

# ChromaDB (vector database - can be large)
chroma_db/

# Logs
*.log
server.log
fastapi.log

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# API Keys (IMPORTANT - never commit these!)
*.key
secrets.txt
EOF
```

### 4. Add All Files to Git

```bash
# Add all files
git add .

# Check what files will be committed
git status

# Commit the files
git commit -m "Initial commit: TechGear AI Customer Support Chatbot

Features:
- 200+ products in catalog
- RAG-based question answering with ChromaDB
- LangGraph workflow for query classification
- Session management with conversation context
- Product-aware follow-up questions
- COD/EMI payment query handling
- FastAPI backend with web interface
- Gemini LLM integration"
```

### 5. Connect to Your GitHub Repository

Replace `YOUR_USERNAME` and `YOUR_REPO_NAME` with your actual GitHub username and repository name:

```bash
# Add remote repository
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# Verify remote was added
git remote -v
```

### 6. Push to GitHub

```bash
# Push to GitHub (main branch)
git push -u origin main

# If you get an error about 'master' vs 'main', try:
git branch -M main
git push -u origin main
```

### 7. Enter GitHub Credentials

When prompted:
- **Username:** Your GitHub username
- **Password:** Use a **Personal Access Token** (not your GitHub password)

#### How to Create a Personal Access Token:

1. Go to https://github.com/settings/tokens
2. Click "Generate new token" → "Generate new token (classic)"
3. Give it a name (e.g., "TechGear Chatbot")
4. Select scopes: Check "repo" (full control of private repositories)
5. Click "Generate token"
6. **COPY THE TOKEN** (you won't see it again!)
7. Use this token as your password when pushing

## Alternative: Push Using SSH

If you prefer SSH:

```bash
# Generate SSH key
ssh-keygen -t ed25519 -C "your.email@example.com"

# Add SSH key to ssh-agent
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519

# Copy your public key
cat ~/.ssh/id_ed25519.pub

# Add it to GitHub:
# 1. Go to https://github.com/settings/keys
# 2. Click "New SSH key"
# 3. Paste your public key
# 4. Save

# Change remote to SSH
git remote set-url origin git@github.com:YOUR_USERNAME/YOUR_REPO_NAME.git

# Push
git push -u origin main
```

## Quick One-Line Command (After Setup)

For future updates:

```bash
git add . && git commit -m "Update: describe your changes" && git push
```

## Example: Complete Flow

```bash
# Step 1: Navigate to project
cd /home/labuser/Customer_support

# Step 2: Initialize
git init
git config user.name "John Doe"
git config user.email "john@example.com"

# Step 3: Create .gitignore (use content from Step 3 above)

# Step 4: Add and commit
git add .
git commit -m "Initial commit: TechGear AI Chatbot"

# Step 5: Connect to GitHub
git remote add origin https://github.com/johndoe/techgear-chatbot.git

# Step 6: Push
git branch -M main
git push -u origin main
```

## What Will Be Uploaded?

✅ **Source Code:**
- `main.py` - FastAPI server
- `src/` - All source modules
- `static/` - Web interface files
- `data/` - Product catalog

✅ **Documentation:**
- `README.md`
- All markdown documentation files
- `requirements.txt`

✅ **Configuration:**
- `setup.sh`
- Test scripts

❌ **NOT Uploaded (in .gitignore):**
- `chroma_db/` - Vector database (too large)
- `.env` - Environment variables with API keys
- `*.log` - Log files
- `__pycache__/` - Python cache

## After Pushing

Your repository will be live at:
```
https://github.com/YOUR_USERNAME/YOUR_REPO_NAME
```

Share this link with anyone who wants to see your project!

## Important Security Notes

🔒 **NEVER commit:**
- API keys
- Passwords
- `.env` files
- Database credentials

✅ **Always use:**
- Environment variables for secrets
- `.gitignore` for sensitive files
- Personal Access Tokens for authentication

## Updating Your Repository

After making changes:

```bash
# Check what changed
git status

# Add changes
git add .

# Or add specific files
git add filename.py

# Commit with message
git commit -m "Fix: Improved COD/EMI query handling"

# Push to GitHub
git push
```

## Create a Great README

Make sure your README.md includes:
- Project description
- Features list
- Installation instructions
- Usage examples
- Screenshots
- API documentation
- License information

---

**Need Help?**
- GitHub Docs: https://docs.github.com
- Git Guide: https://git-scm.com/book/en/v2
