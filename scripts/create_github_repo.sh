#!/bin/bash
# Script to create GitHub repository and push code
# Usage: ./scripts/create_github_repo.sh [repository-name] [your-github-username]

REPO_NAME="${1:-llm-medication-verification-system}"
GITHUB_USER="${2:-${GITHUB_USER:-}}"

echo "🚀 Creating GitHub Repository: $REPO_NAME"
echo ""

# Check if GitHub token is set
if [ -z "$GITHUB_TOKEN" ]; then
    echo "⚠️  GITHUB_TOKEN environment variable not set"
    echo ""
    echo "To create a GitHub Personal Access Token:"
    echo "1. Go to: https://github.com/settings/tokens"
    echo "2. Click 'Generate new token' → 'Generate new token (classic)'"
    echo "3. Give it a name (e.g., 'LLM-Medication-Project')"
    echo "4. Select scopes: repo (all)"
    echo "5. Click 'Generate token'"
    echo "6. Copy the token"
    echo ""
    echo "Then run:"
    echo "export GITHUB_TOKEN=your_token_here"
    echo "./scripts/create_github_repo.sh $REPO_NAME $GITHUB_USER"
    echo ""
    exit 1
fi

# Check if username is provided
if [ -z "$GITHUB_USER" ]; then
    echo "⚠️  GitHub username not provided"
    echo ""
    echo "Usage:"
    echo "  ./scripts/create_github_repo.sh [repo-name] [github-username]"
    echo ""
    echo "Or set GITHUB_USER environment variable:"
    echo "  export GITHUB_USER=your-username"
    echo ""
    exit 1
fi

echo "📋 Creating repository on GitHub..."
echo "Repository: $GITHUB_USER/$REPO_NAME"
echo ""

# Create repository via GitHub API
RESPONSE=$(curl -s -w "\n%{http_code}" -X POST \
    -H "Authorization: token $GITHUB_TOKEN" \
    -H "Accept: application/vnd.github.v3+json" \
    https://api.github.com/user/repos \
    -d "{\"name\":\"$REPO_NAME\",\"description\":\"LLM-Powered Medication Verification System - Multi-modal RAG pipeline with LangChain agentic orchestration\",\"private\":false}")

HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | sed '$d')

if [ "$HTTP_CODE" == "201" ]; then
    echo "✅ Repository created successfully!"
    echo ""
    
    # Add remote and push
    if git remote get-url origin &>/dev/null; then
        echo "Updating existing remote..."
        git remote set-url origin "https://github.com/$GITHUB_USER/$REPO_NAME.git"
    else
        echo "Adding remote repository..."
        git remote add origin "https://github.com/$GITHUB_USER/$REPO_NAME.git"
    fi
    
    echo ""
    echo "📤 Pushing code to GitHub..."
    git push -u origin main
    
    if [ $? -eq 0 ]; then
        echo ""
        echo "🎉 Success! Repository is now on GitHub:"
        echo "   https://github.com/$GITHUB_USER/$REPO_NAME"
    else
        echo ""
        echo "⚠️  Push failed. You may need to set up authentication."
        echo "Repository URL: https://github.com/$GITHUB_USER/$REPO_NAME"
        echo ""
        echo "To push manually:"
        echo "  git push -u origin main"
    fi
else
    echo "❌ Failed to create repository"
    echo "HTTP Code: $HTTP_CODE"
    echo "Response: $BODY"
    echo ""
    
    if echo "$BODY" | grep -q "name already exists"; then
        echo "Repository already exists. Adding remote and pushing..."
        if git remote get-url origin &>/dev/null; then
            git remote set-url origin "https://github.com/$GITHUB_USER/$REPO_NAME.git"
        else
            git remote add origin "https://github.com/$GITHUB_USER/$REPO_NAME.git"
        fi
        git push -u origin main
    fi
fi

