#!/usr/bin/env python3
"""
Download + Convert Pipeline
Downloads APK from APKPure and converts XAPK to APK automatically.
"""

import subprocess
import sys
import os
import time

APKEEP = os.path.join(os.path.dirname(__file__), "bin", "apkeep.exe")
XAPK_TO_APK = os.path.join(os.path.dirname(__file__), "xapk_to_apk.py")
DOWNLOADS = os.path.join(os.path.dirname(__file__), "downloads")


def download(package_id: str, source: str = "apk-pure") -> str | None:
    """Download a single APK by package ID. Returns path to downloaded file or None."""
    os.makedirs(DOWNLOADS, exist_ok=True)
    print(f"[→] Downloading {package_id} from {source}...")
    start = time.time()

    cmd = [APKEEP, "-a", package_id]
    if source != "apk-pure":
        cmd += ["-d", source]
    cmd.append(DOWNLOADS)

    result = subprocess.run(cmd, capture_output=False)
    elapsed = time.time() - start

    if result.returncode == 0:
        print(f"[✓] Downloaded in {elapsed:.1f}s")
        # Find the downloaded file
        files = [f for f in os.listdir(DOWNLOADS) if package_id.replace('@', '@') in f]
        if files:
            return os.path.join(DOWNLOADS, files[-1])
        return None
    else:
        print(f"[✗] Failed after {elapsed:.1f}s")
        return None


def convert_xapk(xapk_path: str, output_path: str = None) -> str | None:
    """Convert XAPK to APK using APKEditor. Returns path to converted APK or None."""
    print(f"[→] Converting {os.path.basename(xapk_path)}...")
    start = time.time()

    cmd = [sys.executable, XAPK_TO_APK, xapk_path]
    if output_path:
        cmd.append(output_path)
    result = subprocess.run(cmd, capture_output=False)
    elapsed = time.time() - start

    if result.returncode == 0:
        print(f"[✓] Converted in {elapsed:.1f}s")
        out = output_path or (os.path.splitext(xapk_path)[0] + "_merged.apk")
        return out if os.path.exists(out) else None
    else:
        print(f"[✗] Conversion failed after {elapsed:.1f}s")
        return None


def main():
    if len(sys.argv) < 2:
        print("Usage: python download_and_convert.py <package.id>")
        sys.exit(1)

    package_id = sys.argv[1]
    
    # Download
    downloaded = download(package_id)
    if not downloaded:
        print("Download failed")
        sys.exit(1)
    
    # Convert if XAPK
    if downloaded.lower().endswith('.xapk'):
        # Output alongside the xapk with _merged suffix
        base = os.path.splitext(downloaded)[0]
        out_apk = base + "_merged.apk"
        converted = convert_xapk(downloaded, out_apk)
        if not converted:
            print("Conversion failed")
            sys.exit(1)
        print(f"\nFinal APK: {converted}")
    else:
        print(f"\nFinal APK: {downloaded}")


if __name__ == "__main__":
    main()
