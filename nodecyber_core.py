#!/usr/bin/env python3
import os
import sys
import subprocess
import json
from pathlib import Path
import socket
import re

# Import our modular components
try:
    from install_nodejs import install_node
    from pm2_manager import install_pm2, safe_pm2_start, pm2_delete, pm2_restart
except ImportError:
    print("❌ Required modules not found. Make sure install_nodejs.py and pm2_manager.py are in the same directory.")
    sys.exit(1)

# =======================
# Config
# =======================
LSWS_CTRL = "/usr/local/lsws/bin/lswsctrl"
HTTPD_CONF = "/usr/local/lsws/conf/httpd_config.conf"
METADATA_FILE = "/var/nodecyber/apps.json"
NODE_PORT_START = 4000
VHOST_CONF_DIR = "/usr/local/lsws/conf/vhosts"

# =======================
# Helpers
# =======================
def load_metadata():
    if os.path.exists(METADATA_FILE):
        with open(METADATA_FILE, "r") as f:
            return json.load(f)
    return {}

def save_metadata(meta):
    Path(os.path.dirname(METADATA_FILE)).mkdir(parents=True, exist_ok=True)
    with open(METADATA_FILE, "w") as f:
        json.dump(meta, f, indent=2)

def port_in_use(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = s.connect_ex(('127.0.0.1', port))
    s.close()
    return result == 0

def pick_free_port(used_ports):
    port = NODE_PORT_START
    while port in used_ports or port_in_use(port):
        port += 1
    return port

def graceful_restart_lsws():
    print("♻️ Restarting LSWS gracefully...")
    subprocess.run([LSWS_CTRL, "restart"], check=True)

# =======================
# OpenLiteSpeed vhost.conf Helpers
# =======================
def get_vhost_conf(domain):
    return os.path.join(VHOST_CONF_DIR, domain, "vhost.conf")

def add_lsws_vhost_proxy(domain):
    conf_path = get_vhost_conf(domain)
    if not os.path.exists(conf_path):
        print(f"❌ vhost.conf not found for {domain}: {conf_path}")
        sys.exit(1)

    handler_name = domain
    with open(conf_path, "r") as f:
        content = f.read()

    context_regex = re.compile(rf'context\s+/\s*{{[^}}]*handler\s+{re.escape(handler_name)}', re.MULTILINE)
    if not context_regex.search(content):
        context_block = f"""
context / {{
  type                    proxy
  handler                 {handler_name}
  addDefaultCharset       off
}}
"""
        with open(conf_path, "a") as f:
            f.write(context_block)
        print(f"🔧 Added proxy context / -> {handler_name}")
    else:
        print(f"⚠️ Proxy context already exists, skipping.")

def remove_lsws_vhost_proxy(domain):
    conf_path = get_vhost_conf(domain)
    if not os.path.exists(conf_path):
        return
    with open(conf_path, "r") as f:
        lines = f.readlines()
    handler_name = domain
    new_lines = []
    skip_block = False
    for line in lines:
        if "context /" in line:
            skip_block = True
        elif skip_block and "}" in line:
            skip_block = False
            continue
        elif skip_block:
            if handler_name in line:
                continue
        if not skip_block:
            new_lines.append(line)
    with open(conf_path, "w") as f:
        f.writelines(new_lines)
    print(f"✅ Removed proxy context for {domain}")

# =======================
# OpenLiteSpeed main httpd_config.conf Helpers
# =======================
def add_lsws_main_extprocessor(domain, port):
    ext_name = domain
    if not os.path.exists(HTTPD_CONF):
        print(f"❌ LSWS main config not found: {HTTPD_CONF}")
        sys.exit(1)

    with open(HTTPD_CONF, "r") as f:
        content = f.read()

    if f"extprocessor {ext_name}" in content:
        print(f"⚠️ extprocessor {ext_name} already exists, skipping.")
        return

    block = f"""

extprocessor {ext_name} {{
  type                    proxy
  address                 127.0.0.1:{port}
  maxConns                100
  initTimeout             30
  retryTimeout            30
  respBuffer              0
}}
"""
    with open(HTTPD_CONF, "a") as f:
        f.write(block)
    print(f"🔧 Added extprocessor {ext_name} to main LSWS config")

def remove_lsws_main_extprocessor(domain):
    ext_name = domain
    if not os.path.exists(HTTPD_CONF):
        return
    with open(HTTPD_CONF, "r") as f:
        lines = f.readlines()
    new_lines = []
    skip_block = False
    for line in lines:
        if f"extprocessor {ext_name}" in line:
            skip_block = True
        elif skip_block and "}" in line:
            skip_block = False
            continue
        if not skip_block:
            new_lines.append(line)
    with open(HTTPD_CONF, "w") as f:
        f.writelines(new_lines)
    print(f"✅ Removed extprocessor {ext_name} from main LSWS config")

# =======================
# Main Commands
# =======================
def install_app(domain, app_dir, start_command, port=None):
    install_node()
    install_pm2()
    meta = load_metadata()
    used_ports = [v['port'] for v in meta.values()]
    port = port or pick_free_port(used_ports)
    app_name = f"{domain}-nodecyber"
    safe_pm2_start(app_name, start_command, app_dir, port)
    add_lsws_main_extprocessor(domain, port)
    add_lsws_vhost_proxy(domain)
    graceful_restart_lsws()
    meta[domain] = {"port": port, "cwd": app_dir, "start_command": start_command, "pm2_name": app_name}
    save_metadata(meta)
    print(f"✅ Node.js environment installed for {domain} on port {port}")

def remove_app(domain):
    meta = load_metadata()
    if domain not in meta:
        print(f"❌ No Node.js app registered for {domain}")
        return
    pm2_delete(meta[domain]["pm2_name"])
    remove_lsws_vhost_proxy(domain)
    remove_lsws_main_extprocessor(domain)
    graceful_restart_lsws()
    meta.pop(domain)
    save_metadata(meta)
    print(f"✅ Node.js environment removed for {domain}")

def restart_app(domain):
    meta = load_metadata()
    if domain not in meta:
        print(f"❌ No Node.js app registered for {domain}")
        return
    pm2_restart(meta[domain]["pm2_name"])
    graceful_restart_lsws()
    print(f"♻️ Node.js app {domain} restarted")

def list_apps():
    meta = load_metadata()
    if not meta:
        print("ℹ️ No Node.js apps installed via NodeCyber")
        return
    print("\n📋 Registered NodeCyber Applications:")
    print("-" * 60)
    for d, info in meta.items():
        print(f"Domain: {d}")
        print(f"  Port: {info['port']}")
        print(f"  Directory: {info['cwd']}")
        print(f"  Start Command: {info['start_command']}")
        print(f"  PM2 Name: {info['pm2_name']}")
        print("-" * 60)