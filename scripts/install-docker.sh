#!/bin/bash
# Install Docker on Azure VM (Ubuntu/Debian)
# Run: curl -fsSL https://raw.githubusercontent.com/nthewara88agent/network-tester/main/scripts/install-docker.sh | bash

set -e

echo "🐳 Installing Docker..."

# Install Docker
curl -fsSL https://get.docker.com | sudo sh

# Add current user to docker group
sudo usermod -aG docker $USER

echo "✅ Docker installed!"
echo ""
echo "⚠️  Log out and back in, then run:"
echo "   curl -fsSL https://raw.githubusercontent.com/nthewara88agent/network-tester/main/scripts/deploy-azure.sh -o deploy.sh"
echo "   chmod +x deploy.sh"
echo "   ./deploy.sh all"
