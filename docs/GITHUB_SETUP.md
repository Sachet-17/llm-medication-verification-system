# GitHub Repository Setup Guide

This guide will help you create a GitHub repository and push your code.

## Option 1: Using the Automated Script (Recommended)

### Prerequisites

1. **GitHub Personal Access Token**
   - Go to: https://github.com/settings/tokens
   - Click "Generate new token" → "Generate new token (classic)"
   - Give it a name (e.g., "LLM-Medication-Project")
   - Select scopes: **repo** (all)
   - Click "Generate token"
   - **Copy and save the token** (you won't see it again!)

### Steps

1. **Set your GitHub token and username:**
   ```bash
   export GITHUB_TOKEN=your_token_here
   export GITHUB_USER=your-username
   ```

2. **Run the script:**
   ```bash
   ./scripts/create_github_repo.sh
   ```

   Or with custom repository name:
   ```bash
   ./scripts/create_github_repo.sh my-repo-name your-username
   ```

The script will:
- ✅ Create the repository on GitHub
- ✅ Add the remote to your local git
- ✅ Push your code to GitHub

## Option 2: Manual Setup (Alternative)

If you prefer to do it manually:

### Step 1: Create Repository on GitHub

1. Go to https://github.com/new
2. Repository name: `llm-medication-verification-system` (or your choice)
3. Description: "LLM-Powered Medication Verification System"
4. Choose Public or Private
5. **DO NOT** initialize with README, .gitignore, or license (we already have these)
6. Click "Create repository"

### Step 2: Add Remote and Push

```bash
# Add remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/llm-medication-verification-system.git

# Push to GitHub
git push -u origin main
```

If you get an error about authentication, you may need to:

1. **Use SSH instead:**
   ```bash
   git remote set-url origin git@github.com:YOUR_USERNAME/llm-medication-verification-system.git
   git push -u origin main
   ```

2. **Or configure Git Credential Manager:**
   ```bash
   git config --global credential.helper osxkeychain  # macOS
   git push -u origin main
   ```

## Option 3: Using GitHub CLI (if installed)

If you have GitHub CLI installed:

```bash
# Login to GitHub
gh auth login

# Create repository and push
gh repo create llm-medication-verification-system --public --source=. --remote=origin --push
```

## Verification

After pushing, verify your repository:

1. Go to: `https://github.com/YOUR_USERNAME/llm-medication-verification-system`
2. You should see all your files and folders
3. The README.md should display on the repository page

## Troubleshooting

### Authentication Issues

**Error: "remote: Support for password authentication was removed"**

- You need to use a Personal Access Token
- Follow Option 1 to create and use a token

**Error: "Permission denied (publickey)"**

- Use HTTPS instead of SSH:
  ```bash
  git remote set-url origin https://github.com/YOUR_USERNAME/llm-medication-verification-system.git
  ```

### Branch Name Issues

**Error: "fatal: The current branch main has no upstream branch"**

```bash
git push -u origin main
```

If your branch is named "master":
```bash
git branch -M main
git push -u origin main
```

### Repository Already Exists

If the repository already exists on GitHub:
```bash
git remote add origin https://github.com/YOUR_USERNAME/repo-name.git
git push -u origin main
```

## Next Steps

After successfully pushing to GitHub:

1. ✅ Add a repository description on GitHub
2. ✅ Add topics/tags: `llm`, `rag`, `fastapi`, `django`, `react`, `medication`, `langchain`
3. ✅ Consider adding a LICENSE file
4. ✅ Enable GitHub Actions if you plan to use CI/CD
5. ✅ Add collaborators if needed

## Repository Settings

Recommended settings on GitHub:

- **General**:
  - Description: "LLM-Powered Medication Verification System using multi-modal RAG pipeline"
  - Topics: Add relevant tags
  - Features: Enable Issues, Projects, Wiki (if needed)

- **Security**:
  - Enable vulnerability alerts
  - Enable dependency graph
  - Enable Dependabot alerts

- **Branches**:
  - Set main as default branch
  - Add branch protection rules if needed

## Commands Reference

```bash
# Check remote
git remote -v

# Update remote URL
git remote set-url origin https://github.com/USERNAME/REPO.git

# Push to GitHub
git push -u origin main

# Check status
git status

# View commits
git log --oneline

# Clone repository (for others)
git clone https://github.com/USERNAME/REPO.git
```

## Support

If you encounter issues:
1. Check the error message carefully
2. Verify your GitHub token has the correct permissions
3. Ensure your local git is properly configured:
   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "your.email@example.com"
   ```

