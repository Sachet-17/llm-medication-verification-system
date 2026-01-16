#!/bin/bash
# Script to set up and push to GitHub repository
# Usage: ./scripts/setup_github.sh [repository-name]

REPO_NAME="${1:-llm-medication-verification-system}"
GITHUB_USER="${GITHUB_USER:-your-username}"

echo "🚀 Setting up GitHub repository: $REPO_NAME"
echo ""

# Check if remote already exists
if git remote get-url origin &>/dev/null; then
    echo "⚠️  Remote 'origin' already exists:"
    git remote get-url origin
    read -p "Do you want to update it? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        git remote set-url origin "https://github.com/$GITHUB_USER/$REPO_NAME.git"
    else
        echo "Keeping existing remote."
    fi
else
    echo "📦 Adding remote repository..."
    git remote add origin "https://github.com/$GITHUB_USER/$REPO_NAME.git"
fi

echo ""
echo "📍 Current remote URL:"
git remote get-url origin

echo ""
echo "📋 Next steps:"
echo "1. Create the repository on GitHub:"
echo "   - Go to https://github.com/new"
echo "   - Repository name: $REPO_NAME"
echo "   - Choose Public or Private"
echo "   - DO NOT initialize with README, .gitignore, or license"
echo "   - Click 'Create repository'"
echo ""
echo "2. Then run this command to push:"
echo "   git push -u origin main"
echo ""
echo "Or if your default branch is 'master':"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""

# Check current branch
CURRENT_BRANCH=$(git branch --show-current)
echo "Current branch: $CURRENT_BRANCH"

if [ "$CURRENT_BRANCH" != "main" ] && [ "$CURRENT_BRANCH" != "master" ]; then
    read -p "Do you want to rename branch to 'main'? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        git branch -M main
        echo "✅ Branch renamed to 'main'"
    fi
fi

