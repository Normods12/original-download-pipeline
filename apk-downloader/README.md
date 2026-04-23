# APK Downloader Pipeline

Downloads APKs from APKPure (no credentials) or Google Play (needs AAS token).
Built on [EFForg/apkeep](https://github.com/EFForg/apkeep) v0.18.0.

## Structure
```
apk-downloader/
  bin/apkeep.exe      ← precompiled Windows binary (v0.18.0)
  downloads/          ← output APKs land here
  download.py         ← Python wrapper
  xapk_to_apk.py      ← XAPK to APK converter
  apps.txt            ← (optional) list of package IDs
```

## Usage

### 1. Download APK (latest or specific version)
```bash
# Latest version
python download.py com.northstar.gratitude

# Specific version
python download.py com.northstar.gratitude@6.8.0
```

### 2. Convert XAPK to APK (if needed)
```bash
python xapk_to_apk.py downloads/com.northstar.gratitude@6.8.0.xapk
```

### 3. List available versions (APKPure only)
```bash
bin/apkeep.exe -l -a com.northstar.gratitude -d apk-pure
```

### 4. Batch (from file)
```bash
python download.py apps.txt
```
`apps.txt` format — one package ID per line, `#` for comments:
```
com.northstar.gratitude
com.instagram.android
# com.skipped.app
```

### Direct apkeep (no Python)
```bash
bin/apkeep.exe -a com.northstar.gratitude downloads/
```

## Sources
| Source | Flag | Credentials |
|--------|------|-------------|
| APKPure (default) | *(omit -d)* | None needed |
| Google Play | `-d google-play -e email -t aas_token` | Google AAS token |
| F-Droid | `-d f-droid` | None needed |

## Notes
- APKPure returns `.xapk` (split APK bundle) by default
- Use `xapk_to_apk.py` to convert `.xapk` → `.apk` (universal APK)
- **Specific versions only work on APKPure or F-Droid, not Google Play**
- Google Play: risk of account termination per their ToS — use a throwaway account
- For automation, pipe a CSV/txt list directly to apkeep or use `download.py`
