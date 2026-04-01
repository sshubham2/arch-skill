#!/usr/bin/env python3
"""
file_stats.py — Codebase statistics extractor.

Usage:
    python file_stats.py <repo_path> [--exclude dir1,dir2]

Outputs a markdown table of every source code file with:
  - File path (relative to repo root)
  - Lines of code
  - TODO/FIXME/HACK count
  - File size (KB)

Also prints summary totals and a top-20 complexity hotspot list.
"""

import os
import sys
import argparse
from pathlib import Path

SOURCE_EXTENSIONS = {
    '.ts', '.tsx', '.js', '.jsx', '.py', '.go', '.rs', '.java', '.kt',
    '.cs', '.cpp', '.c', '.h', '.rb', '.php', '.swift', '.scala',
    '.ex', '.exs', '.elm', '.vue', '.svelte', '.css', '.scss', '.sql',
    '.sh', '.bash', '.tf', '.yaml', '.yml', '.json', '.toml', '.prisma'
}

DEFAULT_EXCLUDE = {
    'node_modules', '.git', 'dist', 'build', 'out', 'target', '.next',
    '__pycache__', '.venv', 'venv', '.tox', 'coverage', '.nyc_output',
    'bower_components', '.gradle', '.idea', '.vscode', 'vendor',
    'generated', 'migrations', '.turbo', 'storybook-static'
}

DEBT_MARKERS = ('TODO', 'FIXME', 'HACK', 'XXX', 'WORKAROUND', 'TEMP', 'DEPRECATED', 'NOSONAR')


def count_debt(lines):
    return sum(1 for line in lines if any(m in line.upper() for m in DEBT_MARKERS))


def analyze_repo(repo_path: Path, exclude_dirs: set) -> list[dict]:
    results = []
    for root, dirs, files in os.walk(repo_path):
        # Prune excluded directories in-place
        dirs[:] = [d for d in dirs if d not in exclude_dirs and not d.startswith('.')]
        for fname in files:
            fpath = Path(root) / fname
            if fpath.suffix.lower() not in SOURCE_EXTENSIONS:
                continue
            rel = fpath.relative_to(repo_path)
            try:
                content = fpath.read_text(encoding='utf-8', errors='ignore')
                lines = content.splitlines()
                results.append({
                    'path': str(rel),
                    'loc': len(lines),
                    'debt': count_debt(lines),
                    'size_kb': round(fpath.stat().st_size / 1024, 1),
                })
            except (OSError, PermissionError):
                pass
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('repo_path', help='Path to repository root')
    parser.add_argument('--exclude', default='', help='Comma-separated extra dirs to exclude')
    args = parser.parse_args()

    repo = Path(args.repo_path)
    if not repo.exists():
        print(f"Error: {repo} does not exist", file=sys.stderr)
        sys.exit(1)

    exclude = DEFAULT_EXCLUDE.copy()
    if args.exclude:
        exclude.update(args.exclude.split(','))

    files = analyze_repo(repo, exclude)
    files.sort(key=lambda f: f['loc'], reverse=True)

    # --- Summary ---
    total_files = len(files)
    total_loc = sum(f['loc'] for f in files)
    total_debt = sum(f['debt'] for f in files)
    total_kb = sum(f['size_kb'] for f in files)

    print("## Codebase Statistics\n")
    print(f"- **Total source files:** {total_files}")
    print(f"- **Total lines of code:** {total_loc:,}")
    print(f"- **Total debt markers (TODO/FIXME/HACK/etc):** {total_debt}")
    print(f"- **Total source size:** {total_kb:.1f} KB\n")

    # --- Top 20 hotspots ---
    print("## Top 20 Largest Files (Complexity Hotspots)\n")
    print("| File | LOC | Debt Markers | Size (KB) |")
    print("|------|-----|--------------|-----------|")
    for f in files[:20]:
        print(f"| `{f['path']}` | {f['loc']} | {f['debt']} | {f['size_kb']} |")

    # --- Top debt files ---
    debt_files = sorted([f for f in files if f['debt'] > 0], key=lambda f: f['debt'], reverse=True)
    if debt_files:
        print(f"\n## Top Debt Files ({len(debt_files)} files with markers)\n")
        print("| File | Debt Markers | LOC |")
        print("|------|-------------|-----|")
        for f in debt_files[:20]:
            print(f"| `{f['path']}` | {f['debt']} | {f['loc']} |")

    # --- Full inventory ---
    print("\n## Full File Inventory\n")
    print("| File | LOC | Debt | Size (KB) |")
    print("|------|-----|------|-----------|")
    for f in files:
        print(f"| `{f['path']}` | {f['loc']} | {f['debt']} | {f['size_kb']} |")


if __name__ == '__main__':
    main()
