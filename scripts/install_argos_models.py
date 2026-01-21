#!/usr/bin/env python3
"""
Script to install Argos Translate models to local models folder.
Run from project root: python scripts/install_argos_models.py
"""
import os
import sys
from pathlib import Path

# Set up paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODELS_DIR = PROJECT_ROOT / "models"
ARGOS_DIR = MODELS_DIR / "argos-translate"

# Configure Argos to use local directory BEFORE importing
os.environ["ARGOS_TRANSLATE_DATA_DIR"] = str(ARGOS_DIR)
os.environ["XDG_DATA_HOME"] = str(MODELS_DIR)

# Create directories
ARGOS_DIR.mkdir(parents=True, exist_ok=True)

# Now import argos
try:
    import argostranslate.package
    import argostranslate.translate
except ImportError:
    print("Error: argostranslate not installed. Run: pip install argostranslate")
    sys.exit(1)


# Default language pairs to install
DEFAULT_PAIRS = [
    ("en", "vi"), ("vi", "en"),
    ("en", "zh"), ("zh", "en"),
    ("en", "ja"), ("ja", "en"),
    ("en", "ko"), ("ko", "en"),
    ("en", "fr"), ("fr", "en"),
    ("en", "de"), ("de", "en"),
    ("en", "es"), ("es", "en"),
    ("en", "it"), ("it", "en"),
    ("en", "pt"), ("pt", "en"),
    ("en", "ru"), ("ru", "en"),
]


def update_package_index():
    """Update the package index."""
    print("Updating Argos package index...")
    argostranslate.package.update_package_index()
    print("Done.\n")


def get_available_packages():
    """Get list of available packages."""
    return argostranslate.package.get_available_packages()


def get_installed_packages():
    """Get list of installed packages."""
    return argostranslate.package.get_installed_packages()


def install_pair(from_code: str, to_code: str):
    """Install a translation pair."""
    available = get_available_packages()
    installed = {(p.from_code, p.to_code) for p in get_installed_packages()}
    
    if (from_code, to_code) in installed:
        print(f"  ✓ {from_code} → {to_code} (already installed)")
        return True
    
    # Find matching package
    for pkg in available:
        if pkg.from_code == from_code and pkg.to_code == to_code:
            print(f"  ⬇ Installing {from_code} → {to_code}...")
            download_path = pkg.download()
            argostranslate.package.install_from_path(download_path)
            print(f"  ✓ {from_code} → {to_code} installed")
            return True
    
    print(f"  ✗ {from_code} → {to_code} not found")
    return False


def list_installed():
    """List all installed packages."""
    installed = get_installed_packages()
    if not installed:
        print("No packages installed.")
        return
    
    print("Installed packages:")
    for pkg in installed:
        print(f"  - {pkg.from_code} → {pkg.to_code}")


def main():
    print(f"Argos Translate Models Directory: {ARGOS_DIR}\n")
    
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        
        if cmd == "list":
            list_installed()
            return
        
        if cmd == "update":
            update_package_index()
            return
        
        if cmd == "install" and len(sys.argv) >= 4:
            from_code = sys.argv[2]
            to_code = sys.argv[3]
            update_package_index()
            install_pair(from_code, to_code)
            return
        
        if cmd == "install-all":
            update_package_index()
            print("Installing default language pairs...\n")
            for from_code, to_code in DEFAULT_PAIRS:
                install_pair(from_code, to_code)
            print("\nDone!")
            return
    
    # Default: show help
    print("Usage:")
    print("  python scripts/install_argos_models.py list           # List installed models")
    print("  python scripts/install_argos_models.py update         # Update package index")
    print("  python scripts/install_argos_models.py install en vi  # Install en→vi")
    print("  python scripts/install_argos_models.py install-all    # Install all default pairs")


if __name__ == "__main__":
    main()
