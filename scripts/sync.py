"""Sync finished papers from <RESEARCHVAULT>/27 - Papers to this repo, rebuild index, and push.

Usage:
    python scripts/sync.py                   # sync all ready papers, rebuild index, commit & push
    python scripts/sync.py --dry-run         # preview changes without writing or pushing
    python scripts/sync.py --no-push         # sync & commit locally without pushing
    python scripts/sync.py --papers slug1    # sync only specific paper folder(s)
    python scripts/sync.py --prune           # also remove papers deleted from 27 - Papers/
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import build_index

REPO_ROOT = Path(__file__).resolve().parent.parent
DEST_PAPERS = REPO_ROOT / "papers"
DEFAULT_VAULT = Path(r"C:\Users\Adam\Documents\Researchvault")
IMAGE_EXTS = {".png", ".svg", ".jpg", ".jpeg", ".webp", ".gif"}
FIG_DIRS = ("figs", "figures")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def normalize_html_bytes(path: Path) -> bytes:
    return path.read_text(encoding="utf-8").replace("\r\n", "\n").encode("utf-8")


def source_paper_date(src_dir: Path) -> str:
    candidates = list(src_dir.glob("*.pdf"))
    html_path = src_dir / "paper.html"
    if html_path.exists():
        candidates.append(html_path)
    if not candidates:
        return datetime.now().strftime("%Y-%m-%d")
    newest = max(p.stat().st_mtime for p in candidates)
    return datetime.fromtimestamp(newest).strftime("%Y-%m-%d")


def is_ready_paper(folder: Path) -> bool:
    if not folder.is_dir():
        return False
    if folder.name.startswith((".", "_")) or folder.name == "__pycache__":
        return False
    return (folder / "paper.html").exists() or any(folder.glob("*.pdf"))


def sync_one_paper(src_dir: Path, dst_dir: Path, dry_run: bool) -> tuple[bool, list[str]]:
    """Sync one paper folder. Returns (changed, detail_lines)."""
    changes: list[str] = []
    expected_rel: set[Path] = set()

    # Collect files to mirror: paper.html, *.pdf, and figs/ images
    files_to_copy: list[tuple[Path, Path, bool]] = []  # (src, dst, is_text_html)

    src_html = src_dir / "paper.html"
    if src_html.exists():
        files_to_copy.append((src_html, dst_dir / "paper.html", True))
        expected_rel.add(Path("paper.html"))

    for pdf in sorted(src_dir.glob("*.pdf")):
        files_to_copy.append((pdf, dst_dir / pdf.name, False))
        expected_rel.add(Path(pdf.name))

    for fig_dir_name in FIG_DIRS:
        src_figs = src_dir / fig_dir_name
        if src_figs.is_dir():
            for img in sorted(src_figs.iterdir()):
                if img.is_file() and img.suffix.lower() in IMAGE_EXTS:
                    rel = Path(fig_dir_name) / img.name
                    files_to_copy.append((img, dst_dir / rel, False))
                    expected_rel.add(rel)

    is_new_paper = not dst_dir.exists()

    for src, dst, is_html in files_to_copy:
        if is_html:
            src_data = normalize_html_bytes(src)
            changed = (not dst.exists()) or (sha256_file(dst) != sha256_bytes(src_data))
            if changed:
                changes.append(f"  {'add' if not dst.exists() else 'update'} {src.relative_to(src_dir)}")
                if not dry_run:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(src_data)
        else:
            changed = (not dst.exists()) or (sha256_file(dst) != sha256_file(src))
            if changed:
                changes.append(f"  {'add' if not dst.exists() else 'update'} {src.relative_to(src_dir)}")
                if not dry_run:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)

    # Remove stale PDFs / figures / paper.html inside dst_dir (keep meta.json and generated index.html)
    if dst_dir.exists():
        for existing in sorted(dst_dir.rglob("*")):
            if not existing.is_file():
                continue
            rel = existing.relative_to(dst_dir)
            if rel.name in {"meta.json", "index.html"} and len(rel.parts) == 1:
                continue
            if rel not in expected_rel:
                changes.append(f"  remove {rel}")
                if not dry_run:
                    existing.unlink()

    # Maintain meta.json with deterministic source date
    meta_path = dst_dir / "meta.json"
    existing_meta: dict = {}
    if meta_path.exists():
        try:
            existing_meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except Exception:
            existing_meta = {}

    if is_new_paper or changes or "date" not in existing_meta:
        new_meta = dict(existing_meta)
        new_meta["date"] = source_paper_date(src_dir)
        meta_text = json.dumps(new_meta, indent=2, ensure_ascii=False) + "\n"
        if (not meta_path.exists()) or (meta_path.read_text(encoding="utf-8") != meta_text):
            if not dry_run:
                dst_dir.mkdir(parents=True, exist_ok=True)
                meta_path.write_text(meta_text, encoding="utf-8", newline="\n")
            if not changes:
                changes.append("  update meta.json")

    return bool(changes), changes


def run_git(args: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=check,
    )


def has_remote() -> bool:
    r = run_git(["remote"], check=False)
    return bool(r.stdout.strip())


def main() -> int:
    ap = argparse.ArgumentParser(description="Sync papers from Researchvault/27 - Papers to GitHub.")
    ap.add_argument("--vault", type=Path, default=None, help="Path to Researchvault (default: $RESEARCHVAULT)")
    ap.add_argument("--papers", nargs="+", default=None, help="Sync only these paper folder slugs")
    ap.add_argument("--prune", action="store_true", help="Remove papers from repo if deleted from 27 - Papers/")
    ap.add_argument("--dry-run", action="store_true", help="Show planned changes without modifying files or pushing")
    ap.add_argument("--no-push", action="store_true", help="Sync and commit locally, skip git push")
    args = ap.parse_args()

    vault = args.vault or Path(os.environ.get("RESEARCHVAULT", str(DEFAULT_VAULT)))
    src_papers = vault / "27 - Papers"
    if not src_papers.is_dir():
        print(f"ERROR: Papers folder not found: {src_papers}", file=sys.stderr)
        return 1

    # Pull latest remote index changes before syncing so pushes stay fast-forward
    if not args.dry_run and not args.no_push and has_remote():
        pull = run_git(["pull", "--rebase", "--autostash"], check=False)
        if pull.returncode != 0 and "no tracking information" not in pull.stderr.lower():
            print("Warning: git pull --rebase reported:", pull.stderr.strip(), file=sys.stderr)

    ready_dirs = {p.name: p for p in sorted(src_papers.iterdir()) if is_ready_paper(p)}
    if args.papers:
        missing = [s for s in args.papers if s not in ready_dirs]
        if missing:
            print(f"ERROR: Ready paper(s) not found in {src_papers}: {', '.join(missing)}", file=sys.stderr)
            return 1
        selected = {s: ready_dirs[s] for s in args.papers}
    else:
        selected = ready_dirs

    added: list[str] = []
    updated: list[str] = []
    removed: list[str] = []

    for slug, src_dir in selected.items():
        dst_dir = DEST_PAPERS / slug
        existed = dst_dir.exists()
        changed, details = sync_one_paper(src_dir, dst_dir, dry_run=args.dry_run)
        if changed:
            (updated if existed else added).append(slug)
            tag = "UPDATE" if existed else "ADD"
            print(f"[{tag}] {slug}")
            for line in details:
                print(line)

    # Check for papers present in repo but absent from source
    if not args.papers and DEST_PAPERS.exists():
        for dst_dir in sorted(p for p in DEST_PAPERS.iterdir() if p.is_dir()):
            if dst_dir.name not in ready_dirs:
                if args.prune:
                    removed.append(dst_dir.name)
                    print(f"[REMOVE] {dst_dir.name}")
                    if not args.dry_run:
                        shutil.rmtree(dst_dir)
                else:
                    print(f"[KEEP] {dst_dir.name} (not in 27 - Papers; pass --prune to remove)")

    if args.dry_run:
        if not (added or updated or removed):
            print("Dry run: everything is already up to date.")
        else:
            print("Dry run complete. No files were written.")
        return 0

    # Rebuild README.md, root index.html, and per-paper reader pages
    build_index.main()

    status = run_git(["status", "--porcelain"]).stdout.strip()
    if not status:
        print("Already up to date. Nothing to commit.")
        return 0

    run_git(["add", "-A"])

    parts: list[str] = []
    if added:
        parts.append(f"Add {', '.join(added)}")
    if updated:
        parts.append(f"Update {', '.join(updated)}")
    if removed:
        parts.append(f"Remove {', '.join(removed)}")
    msg = "; ".join(parts) if parts else "Update research index"

    run_git(["commit", "-m", msg])
    print(f"Committed: {msg}")

    if args.no_push:
        print("Skipped push (--no-push).")
        return 0

    if not has_remote():
        print("No git remote configured; commit kept locally.")
        return 0

    push = run_git(["push"], check=False)
    if push.returncode != 0:
        print("ERROR: git push failed:", file=sys.stderr)
        print(push.stderr, file=sys.stderr)
        return push.returncode

    print(f"Published to {build_index.GITHUB_URL}")
    print(f"Web index:    {build_index.PAGES_URL}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
