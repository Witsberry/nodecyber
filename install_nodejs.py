#!/usr/bin/env python3
import os
import sys
import subprocess

def check_command(cmd):
    return subprocess.run(['which', cmd], capture_output=True).returncode == 0

def install_node():
    if not check_command("node"):
        print("📦 Installing Node.js...")
        subprocess.run("curl -fsSL https://deb.nodesource.com/setup_lts.x | bash -", shell=True, check=True)
        subprocess.run(["apt-get", "install", "-y", "nodejs"], check=True)
        print("✅ Node.js installed")
    else:
        print("✅ Node.js already installed")

def print_help():
    help_text = """
NodeCyber Node.js Installer

USAGE:
    python3 install_nodejs.py [OPTIONS]

OPTIONS:
    --help, -h      Show this help message
    --force         Force reinstall Node.js even if already installed

DESCRIPTION:
    Installs the latest LTS version of Node.js using the official NodeSource repository.
    This script will:
    • Add the NodeSource repository
    • Install Node.js and npm
    • Verify the installation

REQUIREMENTS:
    • Root privileges (sudo)
    • Internet connection
    • Ubuntu/Debian-based system
"""
    print(help_text.strip())

def main():
    if len(sys.argv) > 1 and sys.argv[1] in ["--help", "-h", "help"]:
        print_help()
        sys.exit(0)
    
    force_install = "--force" in sys.argv
    
    if force_install and check_command("node"):
        print("🔄 Force reinstalling Node.js...")
        subprocess.run(["apt-get", "remove", "-y", "nodejs", "npm"], check=False)
    
    install_node()
    
    node_version = subprocess.run(["node", "--version"], capture_output=True, text=True)
    npm_version = subprocess.run(["npm", "--version"], capture_output=True, text=True)
    
    if node_version.returncode == 0 and npm_version.returncode == 0:
        print(f"✅ Installation complete!")
        print(f"   Node.js: {node_version.stdout.strip()}")
        print(f"   npm: {npm_version.stdout.strip()}")
    else:
        print("❌ Installation verification failed")
        sys.exit(1)

if __name__ == "__main__":
    main()