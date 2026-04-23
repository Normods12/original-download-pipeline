#!/usr/bin/env python3
"""
XAPK to APK Converter
Uses APKEditor (REAndroid/APKEditor) to properly merge split APKs.
Requires: Java 17+, APKEditor.jar in bin/
Source: https://github.com/REAndroid/APKEditor
"""

import zipfile
import subprocess
import sys
import os
import shutil
import tempfile

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
APKEDITOR = os.path.join(SCRIPT_DIR, "bin", "APKEditor.jar")


def check_requirements():
    """Check Java and APKEditor are available."""
    # Check Java
    result = subprocess.run(["java", "-version"], capture_output=True)
    if result.returncode != 0:
        print("[✗] Java not found. Install Java 17+ and add to PATH.")
        return False

    # Check APKEditor
    if not os.path.exists(APKEDITOR):
        print(f"[✗] APKEditor.jar not found at: {APKEDITOR}")
        print("    Download from: https://github.com/REAndroid/APKEditor/releases")
        return False

    return True


def convert(xapk_path: str, output_path: str = None) -> str | None:
    """
    Convert XAPK to a proper universal APK using APKEditor.
    Returns path to output APK or None on failure.
    """
    if not check_requirements():
        return None

    xapk_path = os.path.abspath(xapk_path)
    if not os.path.exists(xapk_path):
        print(f"[✗] File not found: {xapk_path}")
        return None

    # Default output path
    if output_path is None:
        base = os.path.splitext(xapk_path)[0]
        output_path = base + "_merged.apk"
    output_path = os.path.abspath(output_path)

    # Extract XAPK to temp dir
    temp_dir = tempfile.mkdtemp(prefix="xapk_")
    try:
        print(f"[→] Extracting {os.path.basename(xapk_path)}...")
        with zipfile.ZipFile(xapk_path, 'r') as z:
            # List contents
            apk_files = [f for f in z.namelist() if f.endswith('.apk')]
            print(f"    Found APKs: {', '.join(apk_files)}")
            z.extractall(temp_dir)

        # Run APKEditor merge
        print(f"[→] Merging with APKEditor...")
        cmd = ["java", "-jar", APKEDITOR, "m", "-i", temp_dir, "-o", output_path]
        result = subprocess.run(cmd, capture_output=True, text=True)

        # APKEditor exits with 1 even on success (known quirk), check output
        output_log = result.stdout + result.stderr
        if "Saved to:" in output_log or os.path.exists(output_path):
            size_mb = os.path.getsize(output_path) / (1024 * 1024)
            print(f"[✓] Merged APK: {os.path.basename(output_path)} ({size_mb:.2f} MB)")
            return output_path
        else:
            print(f"[✗] APKEditor failed:")
            print(output_log)
            return None

    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


def main():
    if len(sys.argv) < 2:
        print("Usage: python xapk_to_apk.py <file.xapk> [output.apk]")
        sys.exit(1)

    xapk_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None

    result = convert(xapk_path, output_path)
    sys.exit(0 if result else 1)


if __name__ == "__main__":
    main()
