#!/usr/bin/env python3
import sys
import os

# Add current directory to Python path for local imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from nodecyber_core import install_app, remove_app, restart_app, list_apps
    from install_nodejs import install_node
    from pm2_manager import install_pm2, pm2_list, pm2_logs, pm2_status
except ImportError as e:
    print(f"❌ Error importing modules: {e}")
    print("Make sure all NodeCyber modules are in the same directory.")
    sys.exit(1)

def print_help():
    help_text = """
NodeCyber - Modular Node.js Application Manager for OpenLiteSpeed

USAGE:
    nodecyber <COMMAND> [OPTIONS]

MAIN COMMANDS:
    install <domain> <app_directory> "<start_command>" [--port <port>]
        Install and configure a Node.js application
        
    remove <domain>
        Remove Node.js application and cleanup configuration
        
    restart <domain>
        Restart Node.js application via PM2
        
    list
        List all installed Node.js applications

SYSTEM COMMANDS:
    install-node [--force]
        Install Node.js LTS (separate from app installation)
        
    install-pm2
        Install PM2 process manager (separate from app installation)
        
    pm2-list
        Show PM2 process list
        
    pm2-logs [app_name]
        Show PM2 logs for all apps or specific app
        
    pm2-status
        Show PM2 status dashboard

HELP:
    --help, -h, help
        Show this help message

EXAMPLES:
    # Install Node.js and PM2 first (optional - auto-installed with apps)
    nodecyber install-node
    nodecyber install-pm2
    
    # Install a Node.js application
    nodecyber install myapp.com /home/myapp.com/public_html "npm start"
    
    # Install with custom port
    nodecyber install api.site.com /home/api.site.com/public_html "node server.js" --port 3001
    
    # Manage applications
    nodecyber list
    nodecyber restart myapp.com
    nodecyber remove myapp.com
    
    # Monitor with PM2
    nodecyber pm2-status
    nodecyber pm2-logs myapp.com-nodecyber

DESCRIPTION:
    NodeCyber is a modular system for deploying and managing Node.js applications
    on OpenLiteSpeed web servers. The system is split into focused components:
    
    • install_nodejs.py - Node.js installation management
    • pm2_manager.py - PM2 process management  
    • nodecyber_core.py - Core application lifecycle
    • nodecyber.py - Main CLI interface

REQUIREMENTS:
    • Root privileges (sudo)
    • OpenLiteSpeed web server installed
    • Internet connection for Node.js installation

FILES:
    /var/nodecyber/apps.json       Application metadata
    /usr/local/lsws/conf/          OpenLiteSpeed configuration directory

For more information, visit: https://github.com/Witsberry/nodecyber
"""
    print(help_text.strip())

def main():
    if len(sys.argv) < 2 or sys.argv[1] in ["--help", "-h", "help"]:
        print_help()
        sys.exit(0)
    
    cmd = sys.argv[1]
    
    # Main application management commands
    if cmd == "install":
        if len(sys.argv) < 5:
            print("Usage: nodecyber install <domain> <app_directory> \"<start_command>\" [--port <port>]")
            sys.exit(1)
        domain = sys.argv[2]
        app_dir = sys.argv[3]
        start_command = sys.argv[4]
        port = None
        if "--port" in sys.argv:
            idx = sys.argv.index("--port")
            port = int(sys.argv[idx + 1])
        install_app(domain, app_dir, start_command, port)
        
    elif cmd == "remove":
        if len(sys.argv) < 3:
            print("Usage: nodecyber remove <domain>")
            sys.exit(1)
        remove_app(sys.argv[2])
        
    elif cmd == "restart":
        if len(sys.argv) < 3:
            print("Usage: nodecyber restart <domain>")
            sys.exit(1)
        restart_app(sys.argv[2])
        
    elif cmd == "list":
        list_apps()
    
    # System installation commands
    elif cmd == "install-node":
        force = "--force" in sys.argv
        if force:
            subprocess.run(["apt-get", "remove", "-y", "nodejs", "npm"], check=False)
        install_node()
        
    elif cmd == "install-pm2":
        install_pm2()
    
    # PM2 management commands
    elif cmd == "pm2-list":
        pm2_list()
        
    elif cmd == "pm2-logs":
        if len(sys.argv) > 2:
            pm2_logs(sys.argv[2])
        else:
            pm2_logs()
            
    elif cmd == "pm2-status":
        pm2_status()
    
    else:
        print(f"❌ Unknown command: {cmd}")
        print("Use 'nodecyber --help' for usage information.")
        sys.exit(1)

if __name__ == "__main__":
    main()