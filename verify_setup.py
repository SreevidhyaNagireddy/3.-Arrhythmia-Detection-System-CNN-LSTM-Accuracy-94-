#!/usr/bin/env python3
"""
Setup Verification Script - Arrhythmia Detection System

Verifies that all components are correctly installed and configured.
Usage: python verify_setup.py
"""

import os
import sys
import importlib
import json
from pathlib import Path

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_status(message, status=None):
    """Print formatted status message"""
    if status == 'success':
        print(f"{Colors.GREEN}✓{Colors.END} {message}")
    elif status == 'error':
        print(f"{Colors.RED}✗{Colors.END} {message}")
    elif status == 'warning':
        print(f"{Colors.YELLOW}⚠{Colors.END} {message}")
    elif status == 'info':
        print(f"{Colors.BLUE}ℹ{Colors.END} {message}")
    else:
        print(f"  {message}")

def check_python_version():
    """Check Python version"""
    print("\n" + "="*70)
    print("Python Environment")
    print("="*70)
    
    version = sys.version_info
    print(f"Python Version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print_status("Python 3.8+ required", 'success')
        return True
    else:
        print_status("Python 3.8+ required, but found 3.{version.minor}", 'error')
        return False

def check_python_packages():
    """Check required Python packages"""
    print("\n" + "="*70)
    print("Python Packages")
    print("="*70)
    
    required_packages = {
        'tensorflow': 'TensorFlow',
        'flask': 'Flask',
        'numpy': 'NumPy',
        'pandas': 'Pandas',
        'sklearn': 'Scikit-learn',
        'scipy': 'SciPy',
    }
    
    all_installed = True
    for package, name in required_packages.items():
        try:
            mod = importlib.import_module(package)
            version = getattr(mod, '__version__', 'unknown')
            print_status(f"{name} {version}", 'success')
        except ImportError:
            print_status(f"{name} NOT INSTALLED", 'error')
            all_installed = False
    
    return all_installed

def check_directories():
    """Check project directory structure"""
    print("\n" + "="*70)
    print("Project Structure")
    print("="*70)
    
    project_root = Path(__file__).parent
    directories = [
        'backend',
        'frontend',
        'models',
        'data',
    ]
    
    all_exist = True
    for directory in directories:
        path = project_root / directory
        if path.exists():
            print_status(f"Directory: {directory}/", 'success')
        else:
            print_status(f"Directory: {directory}/ NOT FOUND", 'error')
            all_exist = False
    
    return all_exist

def check_files():
    """Check required files"""
    print("\n" + "="*70)
    print("Required Files")
    print("="*70)
    
    project_root = Path(__file__).parent
    files = {
        'backend/app.py': 'Flask API server',
        'backend/model.py': 'CNN-LSTM model',
        'backend/train.py': 'Training script',
        'backend/utils.py': 'Data utilities',
        'backend/config.py': 'Configuration',
        'backend/requirements.txt': 'Dependencies',
        'frontend/index.html': 'Web interface',
        'frontend/style.css': 'Styling',
        'frontend/script.js': 'Frontend logic',
        'README.md': 'Documentation',
        'API_DOCS.md': 'API reference',
        'MODEL_ARCHITECTURE.md': 'Model documentation',
    }
    
    all_exist = True
    for filepath, description in files.items():
        path = project_root / filepath
        if path.exists():
            print_status(f"{filepath:<40} - {description}", 'success')
        else:
            print_status(f"{filepath:<40} - {description} NOT FOUND", 'error')
            all_exist = False
    
    return all_exist

def check_model_files():
    """Check for trained model files"""
    print("\n" + "="*70)
    print("Trained Model Files")
    print("="*70)
    
    project_root = Path(__file__).parent
    
    model_paths = {
        'models/arrhythmia_model.h5': 'Main model',
        'models/training_history.json': 'Training history',
    }
    
    all_exist = True
    for filepath, description in model_paths.items():
        path = project_root / filepath
        if path.exists():
            size = path.stat().st_size / (1024*1024)  # MB
            print_status(f"{filepath:<40} - {description} ({size:.1f} MB)", 'success')
        else:
            print_status(f"{filepath:<40} - {description} NOT FOUND", 'warning')
            all_exist = False
    
    if not all_exist:
        print_status("Run 'python backend/train.py' to train the model", 'info')
    
    return all_exist

def check_ports():
    """Check if required ports are available"""
    print("\n" + "="*70)
    print("Network Configuration")
    print("="*70)
    
    try:
        import socket
        
        ports_to_check = [
            (5000, 'Flask API'),
            (80, 'HTTP (nginx)'),
            (443, 'HTTPS (nginx)'),
        ]
        
        for port, service in ports_to_check:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex(('127.0.0.1', port))
            sock.close()
            
            if result == 0:
                print_status(f"Port {port:<6} ({service:<20}) - IN USE", 'warning')
            else:
                print_status(f"Port {port:<6} ({service:<20}) - Available", 'success')
        
        return True
    except Exception as e:
        print_status(f"Could not check ports: {e}", 'error')
        return False

def check_frontend_files():
    """Verify frontend files integrity"""
    print("\n" + "="*70)
    print("Frontend Files")
    print("="*70)
    
    project_root = Path(__file__).parent
    
    frontend_files = [
        'frontend/index.html',
        'frontend/style.css',
        'frontend/script.js',
    ]
    
    all_valid = True
    for filepath in frontend_files:
        path = project_root / filepath
        
        if not path.exists():
            print_status(f"{filepath} - NOT FOUND", 'error')
            all_valid = False
            continue
        
        size = path.stat().st_size
        
        # Check if file has content
        if size > 100:
            print_status(f"{filepath} ({size} bytes)", 'success')
        else:
            print_status(f"{filepath} ({size} bytes) - EMPTY", 'error')
            all_valid = False
    
    return all_valid

def check_configuration():
    """Check configuration"""
    print("\n" + "="*70)
    print("Configuration")
    print("="*70)
    
    try:
        # Check if we can import config
        sys.path.insert(0, str(Path(__file__).parent / 'backend'))
        import config
        
        print_status("Config module loaded successfully", 'success')
        print(f"  Model input shape: {config.MODEL_CONFIG['input_shape']}")
        print(f"  Number of classes: {config.MODEL_CONFIG['num_classes']}")
        print(f"  Training epochs: {config.TRAINING_CONFIG['epochs']}")
        print(f"  Batch size: {config.TRAINING_CONFIG['batch_size']}")
        
        return True
    except Exception as e:
        print_status(f"Error loading configuration: {e}", 'error')
        return False

def print_summary(checks):
    """Print verification summary"""
    print("\n" + "="*70)
    print("Verification Summary")
    print("="*70)
    
    passed = sum(checks.values())
    total = len(checks)
    percentage = (passed / total * 100) if total > 0 else 0
    
    for check_name, result in checks.items():
        status = 'success' if result else 'error'
        print_status(f"{check_name:<40}", status)
    
    print(f"\nPassed: {passed}/{total} ({percentage:.0f}%)")
    
    if percentage == 100:
        print_status("\n✓ All checks passed! System is ready to use.", 'success')
    elif percentage >= 80:
        print_status("\n⚠ Most checks passed. Some components may need setup.", 'warning')
    else:
        print_status("\n✗ Several checks failed. Review the errors above.", 'error')
    
    return percentage == 100

def main():
    """Run verification"""
    print("\n")
    print(f"{Colors.BLUE}{'='*70}{Colors.END}")
    print(f"{Colors.BLUE}Arrhythmia Detection System - Setup Verification{Colors.END}")
    print(f"{Colors.BLUE}{'='*70}{Colors.END}")
    
    checks = {
        'Python Version': check_python_version(),
        'Python Packages': check_python_packages(),
        'Directory Structure': check_directories(),
        'Required Files': check_files(),
        'Frontend Files': check_frontend_files(),
        'Configuration': check_configuration(),
        'Port Availability': check_ports(),
        'Model Files': check_model_files(),
    }
    
    success = print_summary(checks)
    
    print("\n" + "="*70)
    print("Next Steps")
    print("="*70)
    
    if not checks['Python Packages']:
        print("1. Install Python packages:")
        print("   cd backend && pip install -r requirements.txt")
    
    if not checks['Model Files']:
        print("2. Train the model:")
        print("   cd backend && python train.py")
    
    print("3. Start the API server:")
    print("   cd backend && python app.py")
    
    print("4. Open browser to:")
    print("   http://localhost:5000")
    
    print("\n" + "="*70 + "\n")
    
    return 0 if success else 1

if __name__ == '__main__':
    sys.exit(main())
