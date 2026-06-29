#!/usr/bin/env python3
"""
EXPENDABLE_SPYDER_BOT - Requirement Checker
Author: Ian Carter Kulani
Version: 3.0.0

Checks all system and Python dependencies for the bot.
"""

import os
import sys
import shutil
import subprocess
import importlib
import platform
import json
from typing import Dict, List, Tuple, Optional

# Color codes
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    RESET = '\033[0m'

def print_header(text: str):
    print(f"\n{Colors.BLUE}{'='*60}{Colors.RESET}")
    print(f"{Colors.CYAN}{Colors.BOLD}{text}{Colors.RESET}")
    print(f"{Colors.BLUE}{'='*60}{Colors.RESET}")

def print_success(text: str):
    print(f"{Colors.GREEN}✅ {text}{Colors.RESET}")

def print_error(text: str):
    print(f"{Colors.RED}❌ {text}{Colors.RESET}")

def print_warning(text: str):
    print(f"{Colors.YELLOW}⚠️ {text}{Colors.RESET}")

def print_info(text: str):
    print(f"{Colors.CYAN}ℹ️ {text}{Colors.RESET}")

class RequirementChecker:
    def __init__(self):
        self.system = platform.system()
        self.architecture = platform.architecture()
        self.python_version = sys.version_info
        self.results = {
            'python': {'status': False, 'details': []},
            'system_tools': {},
            'python_packages': {},
            'optional_tools': {},
            'recommended': {}
        }
    
    def check_python(self) -> bool:
        """Check Python version"""
        print_header("🐍 Python Environment")
        
        required_version = (3, 7)
        current = (self.python_version.major, self.python_version.minor)
        
        print_info(f"Python Version: {self.python_version.major}.{self.python_version.minor}.{self.python_version.micro}")
        print_info(f"Python Path: {sys.executable}")
        print_info(f"Platform: {platform.platform()}")
        
        if current >= required_version:
            print_success(f"Python {self.python_version.major}.{self.python_version.minor} detected (>= 3.7 required)")
            self.results['python']['status'] = True
            return True
        else:
            print_error(f"Python {self.python_version.major}.{self.python_version.minor} detected (>= 3.7 required)")
            self.results['python']['status'] = False
            return False
    
    def check_pip(self) -> bool:
        """Check pip installation"""
        try:
            result = subprocess.run([sys.executable, '-m', 'pip', '--version'], 
                                   capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                version = result.stdout.split()[1]
                print_success(f"pip {version} available")
                return True
            else:
                print_error("pip not available")
                return False
        except Exception as e:
            print_error(f"pip check failed: {e}")
            return False
    
    def check_system_tools(self) -> Dict[str, bool]:
        """Check required system tools"""
        print_header("🔧 System Tools")
        
        tools = {
            'nmap': ['nmap', '--version'],
            'curl': ['curl', '--version'],
            'ping': ['ping', '-c', '1', '127.0.0.1'],
            'whois': ['whois', '--version'],
            'traceroute': ['traceroute', '--version'],
            'dig': ['dig', '-v'],
            'nc': ['nc', '-h'],
            'ssh': ['ssh', '-V'],
            'wget': ['wget', '--version'],
            'git': ['git', '--version']
        }
        
        results = {}
        for tool, cmd in tools.items():
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=3)
                if result.returncode == 0 or result.stderr:
                    print_success(f"{tool} - available")
                    results[tool] = True
                else:
                    print_warning(f"{tool} - not found")
                    results[tool] = False
            except Exception:
                print_warning(f"{tool} - not found")
                results[tool] = False
        
        self.results['system_tools'] = results
        return results
    
    def check_optional_tools(self) -> Dict[str, bool]:
        """Check optional tools"""
        print_header("🔧 Optional Tools")
        
        optional = {
            'nikto': ['nikto', '-Version'],
            'signal-cli': ['signal-cli', '--version'],
            'mtr': ['mtr', '--version'],
            'fping': ['fping', '-v'],
            'iptables': ['iptables', '--version']
        }
        
        results = {}
        for tool, cmd in optional.items():
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=3)
                if result.returncode == 0 or result.stderr:
                    print_success(f"{tool} - available")
                    results[tool] = True
                else:
                    print_warning(f"{tool} - not found (optional)")
                    results[tool] = False
            except Exception:
                print_warning(f"{tool} - not found (optional)")
                results[tool] = False
        
        self.results['optional_tools'] = results
        return results
    
    def check_python_packages(self) -> Dict[str, bool]:
        """Check required Python packages"""
        print_header("📦 Python Packages")
        
        required = [
            'requests', 'psutil', 'colorama', 'cryptography',
            'paramiko', 'pynput', 'discord', 'telethon',
            'slack_sdk', 'Flask', 'flask_socketio', 'flask_cors',
            'scapy', 'beautifulsoup4', 'whois', 'qrcode',
            'pyshorteners', 'matplotlib', 'seaborn', 'numpy',
            'reportlab', 'aiohttp', 'websocket'
        ]
        
        results = {}
        
        for package in required:
            try:
                module = importlib.import_module(package.replace('-', '_'))
                version = getattr(module, '__version__', 'unknown')
                print_success(f"{package} {version} - installed")
                results[package] = True
            except ImportError:
                try:
                    # Try alternate import name
                    alt_name = package.replace('-', '_')
                    module = importlib.import_module(alt_name)
                    version = getattr(module, '__version__', 'unknown')
                    print_success(f"{package} {version} - installed")
                    results[package] = True
                except ImportError:
                    print_error(f"{package} - not installed")
                    results[package] = False
        
        self.results['python_packages'] = results
        return results
    
    def check_recommended_packages(self) -> Dict[str, bool]:
        """Check recommended Python packages"""
        print_header("📦 Recommended Packages (Optional)")
        
        recommended = [
            ('tensorflow', 'ML/AI support'),
            ('scikit-learn', 'Machine Learning'),
            ('pandas', 'Data processing'),
            ('Pillow', 'Image processing'),
            ('opencv-python', 'Computer vision'),
            ('boto3', 'AWS integration'),
            ('google-cloud-storage', 'GCP integration'),
            ('azure-storage-blob', 'Azure integration'),
            ('twilio', 'SMS notifications'),
            ('pushbullet', 'Push notifications')
        ]
        
        results = {}
        
        for package, desc in recommended:
            try:
                module = importlib.import_module(package.replace('-', '_'))
                version = getattr(module, '__version__', 'unknown')
                print_success(f"{package} {version} - installed ({desc})")
                results[package] = True
            except ImportError:
                try:
                    alt_name = package.replace('-', '_')
                    module = importlib.import_module(alt_name)
                    version = getattr(module, '__version__', 'unknown')
                    print_success(f"{package} {version} - installed ({desc})")
                    results[package] = True
                except ImportError:
                    print_warning(f"{package} - not installed ({desc})")
                    results[package] = False
        
        self.results['recommended'] = results
        return results
    
    def check_permissions(self) -> Dict[str, bool]:
        """Check required permissions"""
        print_header("🔒 Permissions Check")
        
        results = {}
        
        # Check admin/root
        try:
            is_admin = os.geteuid() == 0
            if is_admin:
                print_success("Running with admin/root privileges")
                results['admin'] = True
            else:
                print_warning("Not running as admin/root (some features may be limited)")
                results['admin'] = False
        except AttributeError:
            # Windows
            try:
                import ctypes
                is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
                if is_admin:
                    print_success("Running with admin privileges")
                    results['admin'] = True
                else:
                    print_warning("Not running as admin (some features may be limited)")
                    results['admin'] = False
            except:
                print_warning("Could not check admin status")
                results['admin'] = False
        
        # Check write permissions in current directory
        try:
            test_file = '.test_write_permission'
            with open(test_file, 'w') as f:
                f.write('test')
            os.remove(test_file)
            print_success("Write permission in current directory")
            results['write'] = True
        except:
            print_error("No write permission in current directory")
            results['write'] = False
        
        # Check network permissions
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.connect(("8.8.8.8", 80))
            sock.close()
            print_success("Network access available")
            results['network'] = True
        except:
            print_warning("Network access may be limited")
            results['network'] = False
        
        self.results['permissions'] = results
        return results
    
    def check_disk_space(self) -> Dict:
        """Check available disk space"""
        print_header("💾 Disk Space")
        
        try:
            import psutil
            disk = psutil.disk_usage('/')
            free_gb = disk.free / (1024**3)
            total_gb = disk.total / (1024**3)
            
            print_info(f"Total: {total_gb:.1f} GB")
            print_info(f"Free: {free_gb:.1f} GB")
            print_info(f"Used: {disk.percent}%")
            
            if free_gb > 1:
                print_success(f"Sufficient disk space ({free_gb:.1f} GB free)")
                result = {'status': True, 'free': free_gb}
            else:
                print_warning(f"Low disk space ({free_gb:.1f} GB free)")
                result = {'status': False, 'free': free_gb}
        except:
            print_warning("Could not check disk space")
            result = {'status': False, 'free': 0}
        
        self.results['disk'] = result
        return result
    
    def check_memory(self) -> Dict:
        """Check available memory"""
        print_header("🧠 Memory")
        
        try:
            import psutil
            memory = psutil.virtual_memory()
            free_gb = memory.available / (1024**3)
            total_gb = memory.total / (1024**3)
            
            print_info(f"Total: {total_gb:.1f} GB")
            print_info(f"Available: {free_gb:.1f} GB")
            print_info(f"Used: {memory.percent}%")
            
            if memory.percent < 90:
                print_success(f"Sufficient memory ({memory.percent}% used)")
                result = {'status': True, 'percent': memory.percent}
            else:
                print_warning(f"High memory usage ({memory.percent}%)")
                result = {'status': False, 'percent': memory.percent}
        except:
            print_warning("Could not check memory")
            result = {'status': False, 'percent': 0}
        
        self.results['memory'] = result
        return result
    
    def check_network_connectivity(self) -> bool:
        """Check network connectivity"""
        print_header("🌐 Network Connectivity")
        
        hosts = [
            ('8.8.8.8', 'Google DNS'),
            ('1.1.1.1', 'Cloudflare DNS'),
            ('google.com', 'Google')
        ]
        
        success_count = 0
        for host, name in hosts:
            try:
                result = subprocess.run(
                    ['ping', '-c', '1', '-W', '2', host],
                    capture_output=True, timeout=5
                )
                if result.returncode == 0:
                    print_success(f"Connected to {name} ({host})")
                    success_count += 1
                else:
                    print_warning(f"Cannot reach {name} ({host})")
            except:
                print_warning(f"Cannot reach {name} ({host})")
        
        # Check DNS resolution
        try:
            import socket
            socket.gethostbyname('google.com')
            print_success("DNS resolution working")
        except:
            print_warning("DNS resolution may be limited")
        
        self.results['network_connectivity'] = {'success_count': success_count, 'total': len(hosts)}
        return success_count > 0
    
    def generate_report(self) -> str:
        """Generate a detailed report"""
        report = []
        report.append("=" * 60)
        report.append("EXPENDABLE_SPYDER_BOT - Requirement Check Report")
        report.append("=" * 60)
        report.append(f"Generated: {subprocess.run(['date'], capture_output=True, text=True).stdout.strip()}")
        report.append(f"System: {platform.system()} {platform.release()}")
        report.append(f"Python: {sys.version}")
        report.append("")
        
        # Python status
        python_status = "✅ PASS" if self.results['python']['status'] else "❌ FAIL"
        report.append(f"Python Environment: {python_status}")
        
        # System tools
        report.append("")
        report.append("System Tools:")
        for tool, status in self.results.get('system_tools', {}).items():
            status_str = "✅" if status else "❌"
            report.append(f"  {status_str} {tool}")
        
        # Optional tools
        report.append("")
        report.append("Optional Tools:")
        for tool, status in self.results.get('optional_tools', {}).items():
            status_str = "✅" if status else "⚠️"
            report.append(f"  {status_str} {tool}")
        
        # Python packages
        report.append("")
        report.append("Python Packages:")
        for package, status in self.results.get('python_packages', {}).items():
            status_str = "✅" if status else "❌"
            report.append(f"  {status_str} {package}")
        
        # Recommended packages
        report.append("")
        report.append("Recommended Packages:")
        for package, status in self.results.get('recommended', {}).items():
            status_str = "✅" if status else "⚠️"
            report.append(f"  {status_str} {package}")
        
        # Permissions
        report.append("")
        report.append("Permissions:")
        for perm, status in self.results.get('permissions', {}).items():
            status_str = "✅" if status else "⚠️"
            report.append(f"  {status_str} {perm}")
        
        # Summary
        report.append("")
        report.append("=" * 60)
        
        # Calculate overall status
        total_checks = 0
        passed_checks = 0
        
        for key in ['system_tools', 'python_packages']:
            for status in self.results.get(key, {}).values():
                total_checks += 1
                if status:
                    passed_checks += 1
        
        percentage = (passed_checks / total_checks * 100) if total_checks > 0 else 0
        
        if percentage >= 80:
            status_text = "🟢 READY TO RUN"
        elif percentage >= 50:
            status_text = "🟡 PARTIALLY READY"
        else:
            status_text = "🔴 NOT READY"
        
        report.append(f"Overall Status: {status_text}")
        report.append(f"Passed: {passed_checks}/{total_checks} ({percentage:.1f}%)")
        report.append("=" * 60)
        
        # Installation instructions
        if percentage < 80:
            report.append("")
            report.append("📋 Installation Instructions:")
            report.append("")
            report.append("  Linux/macOS:")
            report.append("    chmod +x install.sh")
            report.append("    ./install.sh")
            report.append("")
            report.append("  Windows:")
            report.append("    install.bat")
            report.append("")
            report.append("  Or install manually:")
            report.append("    pip install -r requirements.txt")
        
        return "\n".join(report)
    
    def run_all_checks(self) -> bool:
        """Run all checks"""
        print(f"\n{Colors.CYAN}{Colors.BOLD}🕷️ EXPENDABLE_SPYDER_BOT - Requirement Checker v3.0.0{Colors.RESET}")
        print(f"{Colors.CYAN}{'='*60}{Colors.RESET}")
        
        # Run checks
        self.check_python()
        self.check_pip()
        self.check_system_tools()
        self.check_optional_tools()
        self.check_python_packages()
        self.check_recommended_packages()
        self.check_permissions()
        self.check_disk_space()
        self.check_memory()
        self.check_network_connectivity()
        
        # Generate and save report
        report = self.generate_report()
        print("\n" + report)
        
        # Save report to file
        report_file = "requirement_check_report.txt"
        with open(report_file, 'w') as f:
            f.write(report)
        print(f"\n{Colors.CYAN}📄 Report saved to: {report_file}{Colors.RESET}")
        
        # Return overall status
        return self.results['python']['status'] and \
               any(self.results.get('system_tools', {}).values()) and \
               any(self.results.get('python_packages', {}).values())


def main():
    """Main entry point"""
    try:
        checker = RequirementChecker()
        success = checker.run_all_checks()
        
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}⚠️ Interrupted by user{Colors.RESET}")
        sys.exit(1)
    except Exception as e:
        print(f"{Colors.RED}❌ Error: {e}{Colors.RESET}")
        sys.exit(1)


if __name__ == "__main__":
    main()