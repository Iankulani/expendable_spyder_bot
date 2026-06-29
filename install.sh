#!/bin/bash
# EXPENDABLE_SPYDER_BOT Installation Script v3.0.0
# Author: Ian Carter Kulani

set -e

echo "🕷️ EXPENDABLE_SPYDER_BOT v3.0.0 - Installation Script"
echo "========================================================"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Check Python version
echo -e "${BLUE}🔍 Checking Python version...${NC}"
PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
if [[ $(echo "$PYTHON_VERSION < 3.7" | bc) -eq 1 ]]; then
    echo -e "${RED}❌ Python 3.7+ required. Found: $PYTHON_VERSION${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Python $PYTHON_VERSION detected${NC}"

# Detect OS
OS="$(uname -s)"
case "${OS}" in
    Linux*)     OS_TYPE="Linux";;
    Darwin*)    OS_TYPE="macOS";;
    *)          OS_TYPE="Unknown";;
esac
echo -e "${GREEN}✅ OS: $OS_TYPE detected${NC}"

# Install system dependencies
echo -e "${BLUE}📦 Installing system dependencies...${NC}"
if [[ "$OS_TYPE" == "Linux" ]]; then
    if command -v apt-get &> /dev/null; then
        sudo apt-get update
        sudo apt-get install -y python3-pip python3-dev build-essential \
            nmap nikto whois traceroute dnsutils netcat-openbsd \
            iptables curl wget git
    elif command -v yum &> /dev/null; then
        sudo yum install -y python3-pip python3-devel gcc \
            nmap nikto whois traceroute bind-utils nc \
            iptables curl wget git
    elif command -v pacman &> /dev/null; then
        sudo pacman -S python-pip python-virtualenv base-devel \
            nmap nikto whois traceroute bind-tools openbsd-netcat \
            iptables curl wget git
    fi
elif [[ "$OS_TYPE" == "macOS" ]]; then
    if ! command -v brew &> /dev/null; then
        echo -e "${YELLOW}⚠️ Homebrew not found. Installing...${NC}"
        /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    fi
    brew install python@3 nmap nikto whois traceroute netcat curl wget git
fi

# Install Signal CLI (optional)
if ! command -v signal-cli &> /dev/null; then
    echo -e "${YELLOW}⚠️ signal-cli not found. Installing...${NC}"
    if [[ "$OS_TYPE" == "Linux" ]]; then
        wget -qO- https://github.com/AsamK/signal-cli/releases/latest/download/signal-cli-*.tar.gz | tar xz -C /tmp
        sudo cp /tmp/signal-cli-*/bin/signal-cli /usr/local/bin/
    elif [[ "$OS_TYPE" == "macOS" ]]; then
        brew install signal-cli
    fi
fi

# Create virtual environment
echo -e "${BLUE}🐍 Creating Python virtual environment...${NC}"
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip setuptools wheel

# Install Python requirements
echo -e "${BLUE}📦 Installing Python dependencies...${NC}"
pip install -r requirements.txt

# Install optional dependencies
echo -e "${BLUE}📦 Installing optional dependencies...${NC}"
pip install flask-socketio flask-cors 2>/dev/null || true
pip install matplotlib seaborn numpy reportlab 2>/dev/null || true
pip install beautifulsoup4 lxml 2>/dev/null || true
pip install pyshorteners python-whois qrcode 2>/dev/null || true

# Create config directory
mkdir -p ~/.expendable_spyder_bot

# Setup permissions
chmod +x expendable_spyder_bot.py

echo -e "${GREEN}✅ Installation complete!${NC}"
echo ""
echo -e "${BLUE}📋 To start the bot:${NC}"
echo "  source venv/bin/activate"
echo "  python3 expendable_spyder_bot.py"
echo ""
echo -e "${BLUE}📋 To run in production:${NC}"
echo "  nohup python3 expendable_spyder_bot.py &"
echo ""
echo -e "${YELLOW}⚠️  For authorized security testing only${NC}"