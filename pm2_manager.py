#!/usr/bin/env python3
import os
import sys
import subprocess
import json

def check_command(cmd):
    return subprocess.run(['which', cmd], capture_output=True).returncode == 0

def install_pm2():
    user = os.environ.get("SUDO_USER", "root")
    home_path = os.path.expanduser(f"~{user}")
    if not check_command("pm2"):
        print("📦 Installing PM2...")
        subprocess.run(["npm", "install", "-g", "pm2"], check=True)
        subprocess.run(["pm2", "startup", "systemd", "-u", user, "--hp", home_path], check=True)
        print("✅ PM2 installed and registered to start on boot")
    else:
        print("✅ PM2 already installed")
        subprocess.run(["pm2", "startup", "systemd", "-u", user, "--hp", home_path], check=True)

def safe_pm2_start(app_name, start_command, cwd, port):
    existing = subprocess.run(["pm2", "jlist"], capture_output=True, text=True)
    if app_name in existing.stdout:
        print(f"⚠️ PM2 process {app_name} exists. Deleting first...")
        subprocess.run(["pm2", "delete", app_name], check=True)

    package_json_path = os.path.join(cwd, "package.json")
    if os.path.exists(package_json_path):
        print("📦 package.json found, running npm install...")
        subprocess.run(["npm", "install"], cwd=cwd, check=True)
        with open(package_json_path, "r") as f:
            pkg = json.load(f)
            if "scripts" in pkg and "build" in pkg["scripts"]:
                print("🔨 Running npm run build...")
                subprocess.run(["npm", "run", "build"], cwd=cwd, check=True)
    else:
        print("⚠️ No package.json found, skipping npm install/build.")

    env = os.environ.copy()
    env["PORT"] = str(port)
    cmd_list = start_command.split()
    
    subprocess.run(["pm2", "start", *cmd_list, "--name", app_name, "--update-env"], cwd=cwd, env=env, check=True)
    subprocess.run(["pm2", "save"], check=True)

def pm2_delete(app_name):
    subprocess.run(["pm2", "delete", app_name], check=True)
    subprocess.run(["pm2", "save"], check=True)

def pm2_restart(app_name):
    subprocess.run(["pm2", "restart", app_name], check=True)
    subprocess.run(["pm2", "save"], check=True)

def pm2_list():
    subprocess.run(["pm2", "list"], check=True)

def pm2_logs(app_name=None):
    if app_name:
        subprocess.run(["pm2", "logs", app_name], check=True)
    else:
        subprocess.run(["pm2", "logs"], check=True)

def pm2_status():
    subprocess.run(["pm2", "status"], check=True)

def print_help():
    help_text = """
NodeCyber PM2 Manager

USAGE:
    python3 pm2_manager.py <COMMAND> [OPTIONS]

COMMANDS:
    install                 Install PM2 globally
    start <name> <cmd> <dir> <port>  Start application with PM2
    stop <name>             Stop PM2 application
    restart <name>          Restart PM2 application
    delete <name>           Delete PM2 application
    list                    List all PM2 processes
    logs [name]             Show logs (all apps or specific app)
    status                  Show PM2 status
    --help, -h              Show this help message

EXAMPLES:
    # Install PM2
    python3 pm2_manager.py install
    
    # Start an app
    python3 pm2_manager.py start myapp "npm start" /var/www/app 3000
    
    # View logs
    python3 pm2_manager.py logs myapp
    
    # List processes
    python3 pm2_manager.py list

DESCRIPTION:
    Manages Node.js applications using PM2 process manager.
    Handles installation, process lifecycle, and monitoring.
"""
    print(help_text.strip())

def main():
    if len(sys.argv) < 2 or sys.argv[1] in ["--help", "-h", "help"]:
        print_help()
        sys.exit(0)
    
    cmd = sys.argv[1]
    
    if cmd == "install":
        install_pm2()
    elif cmd == "start":
        if len(sys.argv) < 6:
            print("Usage: pm2_manager.py start <name> <start_command> <directory> <port>")
            sys.exit(1)
        safe_pm2_start(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]))
    elif cmd == "stop":
        if len(sys.argv) < 3:
            print("Usage: pm2_manager.py stop <name>")
            sys.exit(1)
        subprocess.run(["pm2", "stop", sys.argv[2]], check=True)
    elif cmd == "restart":
        if len(sys.argv) < 3:
            print("Usage: pm2_manager.py restart <name>")
            sys.exit(1)
        pm2_restart(sys.argv[2])
    elif cmd == "delete":
        if len(sys.argv) < 3:
            print("Usage: pm2_manager.py delete <name>")
            sys.exit(1)
        pm2_delete(sys.argv[2])
    elif cmd == "list":
        pm2_list()
    elif cmd == "logs":
        if len(sys.argv) > 2:
            pm2_logs(sys.argv[2])
        else:
            pm2_logs()
    elif cmd == "status":
        pm2_status()
    else:
        print(f"Unknown command: {cmd}")
        print_help()
        sys.exit(1)

if __name__ == "__main__":
    main()