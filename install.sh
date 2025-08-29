#!/bin/bash

# NodeCyber Installation Script
# This script downloads NodeCyber from GitHub and sets it up on your system

set -e

REPO_URL="https://github.com/Witsberry/nodecyber"
RAW_BASE_URL="https://raw.githubusercontent.com/Witsberry/nodecyber/main"
INSTALL_DIR="/opt/nodecyber"
BIN_LINK="/usr/local/bin/nodecyber"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

echo_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

echo_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

echo_error() {
    echo -e "${RED}❌ $1${NC}"
    exit 1
}

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo_error "This script must be run as root (use sudo)"
fi

# Check if OpenLiteSpeed is installed
if [[ ! -f "/usr/local/lsws/bin/lswsctrl" ]]; then
    echo_error "OpenLiteSpeed not found. Please install OpenLiteSpeed first."
fi

echo_info "Starting NodeCyber installation..."

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo_info "Installing Python 3..."
    apt-get update
    apt-get install -y python3 python3-pip
fi

# Create installation directory
echo_info "Creating installation directory: $INSTALL_DIR"
mkdir -p "$INSTALL_DIR"
cd "$INSTALL_DIR"

# Download NodeCyber files
echo_info "Downloading NodeCyber modules from GitHub..."

files=(
    "nodecyber.py"
    "nodecyber_core.py" 
    "install_nodejs.py"
    "pm2_manager.py"
)

for file in "${files[@]}"; do
    echo_info "Downloading $file..."
    if ! curl -fsSL "$RAW_BASE_URL/$file" -o "$file"; then
        echo_error "Failed to download $file"
    fi
done

# Download original script as backup
echo_info "Downloading original nodecyber.py as backup..."
curl -fsSL "$RAW_BASE_URL/nodecyber.py" -o "nodecyber_original.py" || echo_warning "Could not download original script"

# Make scripts executable
echo_info "Making scripts executable..."
chmod +x *.py

# Create symbolic link
echo_info "Creating system-wide command link..."
if [[ -L "$BIN_LINK" ]]; then
    rm "$BIN_LINK"
fi
ln -sf "$INSTALL_DIR/nodecyber.py" "$BIN_LINK"

# Verify installation
echo_info "Verifying installation..."
if command -v nodecyber &> /dev/null; then
    echo_success "NodeCyber installed successfully!"
    echo_info "Installation location: $INSTALL_DIR"
    echo_info "Command: nodecyber"
    echo ""
    echo_info "Quick start:"
    echo "  sudo nodecyber install myapp.com /path/to/app \"npm start\""
    echo "  sudo nodecyber list"
    echo "  sudo nodecyber --help"
    echo ""
    echo_info "For detailed documentation, visit: $REPO_URL"
else
    echo_error "Installation verification failed. NodeCyber command not found."
fi

# Optional: Install Node.js and PM2 immediately
read -p "Would you like to install Node.js and PM2 now? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo_info "Installing Node.js..."
    nodecyber install-node
    echo_info "Installing PM2..."
    nodecyber install-pm2
    echo_success "System dependencies installed!"
fi

echo ""
echo_success "NodeCyber installation complete! 🎉"
echo_info "Use 'sudo nodecyber --help' to get started."