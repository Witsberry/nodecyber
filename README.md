# NodeCyber 🚀

A modular Node.js application manager for OpenLiteSpeed web servers. NodeCyber automates the deployment, configuration, and management of Node.js applications with automatic reverse proxy setup.

## ✨ Features

- **Automatic Node.js Installation** - Installs latest LTS Node.js if not present
- **PM2 Process Management** - Manages applications with PM2 for reliability
- **OpenLiteSpeed Integration** - Configures reverse proxy automatically
- **Port Management** - Auto-assigns available ports starting from 4000
- **Application Lifecycle** - Install, remove, restart, and list applications
- **Modular Architecture** - Separated concerns for better maintainability

## 🛠️ Installation

### Quick Install (Recommended)

```bash
curl -fsSL https://raw.githubusercontent.com/Witsberry/nodecyber/main/install.sh | bash
```

### Manual Installation

1. Clone the repository:
```bash
git clone https://github.com/Witsberry/nodecyber.git
cd nodecyber
```

2. Make scripts executable:
```bash
chmod +x *.py
sudo ln -sf $(pwd)/nodecyber.py /usr/local/bin/nodecyber
```

## 📋 Requirements

- **OpenLiteSpeed** web server installed and running
- **Root privileges** (sudo access required)
- **Internet connection** for Node.js installation
- **Ubuntu/Debian-based** system (for Node.js installation script)

## 🚀 Quick Start

1. **Install a Node.js application:**
```bash
sudo nodecyber install myapp.com /home/myapp.com/public_html "npm start"
```

2. **List all managed applications:**
```bash
sudo nodecyber list
```

3. **Restart an application:**
```bash
sudo nodecyber restart myapp.com
```

4. **Remove an application:**
```bash
sudo nodecyber remove myapp.com
```

## 📖 Usage

### Main Commands

#### Install Application
```bash
nodecyber install <domain> <app_directory> "<start_command>" [--port <port>]
```

**Arguments:**
- `domain` - Domain name for the application (e.g., `api.mysite.com`)
- `app_directory` - Full path to Node.js application directory
- `start_command` - Command to start the application (quoted)
- `--port` - Optional custom port (auto-assigned if not specified)

**Examples:**
```bash
# Basic installation with default port (4000)
nodecyber install example.com /home/example.com/public_html "npm start"

# With custom port
nodecyber install api.example.com /home/api.example.com/public_html "node server.js" --port 5000

# Express.js application
nodecyber install shop.example.com /home/shop.example.com/public_html "npm run production"
```

#### Remove Application
```bash
nodecyber remove <domain>
```

Completely removes the application, PM2 process, and OpenLiteSpeed configuration.

#### Restart Application
```bash
nodecyber restart <domain>
```

Restarts the PM2 process and gracefully restarts OpenLiteSpeed.

#### List Applications
```bash
nodecyber list
```

Shows all applications managed by NodeCyber with their configuration details.

### System Commands

#### Install Node.js
```bash
nodecyber install-node [--force]
```

Installs Node.js LTS separately. Use `--force` to reinstall if already present.

#### Install PM2
```bash
nodecyber install-pm2
```

Installs PM2 process manager separately and configures system startup.

### Monitoring Commands

#### PM2 Process List
```bash
nodecyber pm2-list
```

#### PM2 Logs
```bash
# All applications
nodecyber pm2-logs

# Specific application
nodecyber pm2-logs myapp.com-nodecyber
```

#### PM2 Status Dashboard
```bash
nodecyber pm2-status
```

## 🏗️ Architecture

NodeCyber is built with a modular architecture:

```
nodecyber/
├── nodecyber.py          # Main CLI interface
├── nodecyber_core.py     # Core application management
├── install_nodejs.py     # Node.js installation module
├── pm2_manager.py        # PM2 management module
├── install.sh           # Quick installation script
└── README.md            # Documentation
```

### Module Responsibilities

- **`nodecyber.py`** - Main CLI interface and command routing
- **`nodecyber_core.py`** - Application lifecycle, OpenLiteSpeed integration
- **`install_nodejs.py`** - Node.js installation and management
- **`pm2_manager.py`** - PM2 process management and monitoring

## 🔧 Configuration

### Application Metadata
Applications are tracked in `/var/nodecyber/apps.json`:

```json
{
  "example.com": {
    "port": 4000,
    "cwd": "/home/example.com/public_html",
    "start_command": "npm start",
    "pm2_name": "example.com-nodecyber"
  }
}
```

### OpenLiteSpeed Configuration

NodeCyber automatically configures:

1. **External Processor** in `/usr/local/lsws/conf/httpd_config.conf`
2. **Proxy Context** in `/usr/local/lsws/conf/vhosts/{domain}/vhost.conf`

## 🛡️ Security Considerations

- Requires root privileges for system-level operations
- Applications run under PM2 with process isolation
- Port allocation prevents conflicts
- OpenLiteSpeed handles SSL/TLS termination

## 🔍 Troubleshooting

### Common Issues

**Application not starting:**
```bash
# Check PM2 logs
nodecyber pm2-logs myapp.com-nodecyber

# Verify PM2 status
nodecyber pm2-status
```

**Port conflicts:**
```bash
# List current applications and ports
nodecyber list

# Check if port is in use
netstat -tlnp | grep :4000
```

**OpenLiteSpeed configuration:**
```bash
# Check main config
sudo cat /usr/local/lsws/conf/httpd_config.conf | grep extprocessor

# Check vhost config
sudo cat /usr/local/lsws/conf/vhosts/example.com/vhost.conf
```

### Reset Configuration

To completely reset NodeCyber:

```bash
# Remove all applications
sudo rm -rf /var/nodecyber/

# Restart OpenLiteSpeed
sudo /usr/local/lsws/bin/lswsctrl restart

# Reset PM2
pm2 kill
pm2 delete all
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details.

## 🆘 Support

- **Issues**: [GitHub Issues](https://github.com/Witsberry/nodecyber/issues)
- **Documentation**: [GitHub Wiki](https://github.com/Witsberry/nodecyber/wiki)
- **Discussions**: [GitHub Discussions](https://github.com/Witsberry/nodecyber/discussions)

## 🎯 Roadmap

- [ ] Nginx reverse proxy support
- [ ] Application health monitoring
- [ ] Web-based management interface
- [ ] Multi-server deployment support

---

**NodeCyber** - Simplifying Node.js deployment on Cyber Panel + OpenLiteSpeed 🌟