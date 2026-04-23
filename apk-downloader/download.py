"""
APK Downloader Pipeline
Uses apkeep (EFForg/apkeep) via APKPure — no Google credentials needed.
Source: https://github.com/EFForg/apkeep
"""

import subprocess
import sys
import os
import time

APKEEP = os.path.join(os.path.dirname(__file__), "bin", "apkeep.exe")
DOWNLOADS = os.path.join(os.path.dirname(__file__), "downloads")


def download(package_id: str, source: str = "apk-pure") -> bool:
    """Download a single APK by package ID. Returns True on success."""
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
        print(f"[✓] Done in {elapsed:.1f}s")
        return True
    else:
        print(f"[✗] Failed after {elapsed:.1f}s")
        return False


def download_list(packages: list[str], source: str = "apk-pure"):
    """Download multiple APKs from a list."""
    results = {}
    for pkg in packages:
        results[pkg] = download(pkg, source)
    return results


if __name__ == "__main__":
    # Single app mode: python download.py com.example.app
    # List mode:       python download.py apps.txt
    if len(sys.argv) < 2:
        print("Usage: python download.py <package.id | apps.txt>")
        sys.exit(1)

    target = sys.argv[1]

    if os.path.isfile(target):
        with open(target) as f:
            packages = [line.strip() for line in f if line.strip() and not line.startswith("#")]
        results = download_list(packages)
        failed = [p for p, ok in results.items() if not ok]
        print(f"\nDone: {len(packages) - len(failed)}/{len(packages)} succeeded")
        if failed:
            print("Failed:", failed)
    else:
        ok = download(target)
        sys.exit(0 if ok else 1)
