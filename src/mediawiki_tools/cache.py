"""List and remove caches in the shared data directory (like `uv cache`).

Caches are files derived from a dump or fetched on demand; they are rebuilt when needed:

    <data>/cache/<wiki>-<date>/   per dump (etymology sections, extracted Lua modules, search-title keys, ...)
    <data>/scribunto/<version>/   Scribunto's Lua library per MediaWiki version

A cache is "in use" when a DB in <data>/db/ refers to it: the dump of <data>/db/<wiki>/<wiki>.db,
and the MediaWiki version that generated that dump. Dumps and DBs themselves are never touched.

    mediawiki-tools cache list           sizes, and which caches are in use
    mediawiki-tools cache prune [-n]     remove caches no DB refers to (-n: only show them)
    mediawiki-tools cache clean [WIKI]   remove all caches, or the dump caches of WIKI
"""
import argparse, os, shutil, sys
from pathlib import Path

from . import paths

HELP = "list and remove caches (cache list / prune / clean)"


def build_parser(add_help=True):
    parser = argparse.ArgumentParser(prog="mediawiki-tools cache", description=HELP, add_help=add_help)
    sub = parser.add_subparsers(dest="action", metavar="ACTION", required=True)
    sub.add_parser("list", help="show caches with their sizes and whether a DB uses them")
    p = sub.add_parser("prune", help="remove caches that no DB uses (old dumps and MediaWiki versions)")
    p.add_argument("-n", "--dry-run", action="store_true", help="only show what would be removed")
    p = sub.add_parser("clean", help="remove all caches, or only the dump caches of the given wikis")
    p.add_argument("wikis", nargs="*", metavar="WIKI")
    p.add_argument("-n", "--dry-run", action="store_true", help="only show what would be removed")
    return parser


def size(path: Path) -> int:
    total = 0
    for root, _, files in os.walk(path):
        for f in files:
            try: total += os.lstat(os.path.join(root, f)).st_size
            except OSError: pass
    return total


def human(n: int) -> str:
    for unit in ("B", "KiB", "MiB", "GiB"):
        if n < 1024 or unit == "GiB": return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024


def wikis():
    """Wikis with a DB in <data>/db/."""
    d = paths.data_dir() / "db"
    return sorted(p.name for p in d.iterdir() if (p / f"{p.name}.db").exists()) if d.is_dir() else []


def in_use():
    """({cache dir name: wiki}, {MediaWiki version: [wikis]}, [wikis whose version is unknown])"""
    dumps, versions, unknown = {}, {}, []
    for wiki in wikis():
        try:
            dumps[paths.dump_name(wiki)] = wiki
        except Exception:
            unknown.append(wiki); continue
        try:
            from .scribunto import mediawiki_version
            versions.setdefault(mediawiki_version(paths.open_db(wiki)), []).append(wiki)
        except Exception:  # dump file missing, etc.
            unknown.append(wiki)
    return dumps, versions, unknown


def entries():
    """[(path, used_by or None)] for the dump caches and Scribunto versions."""
    dumps, versions, unknown = in_use()
    out = []
    cache = paths.data_dir() / "cache"
    if cache.is_dir():
        for p in sorted(cache.iterdir()):
            out.append((p, dumps.get(p.name)))
    scribunto = paths.scribunto_dir()
    if scribunto.is_dir():
        for p in sorted(scribunto.iterdir()):
            used = versions.get(p.name)
            # a version may still be needed by a DB whose version could not be read: keep it
            out.append((p, ", ".join(used) if used else ("?" if unknown else None)))
    return out


def remove(targets, dry_run):
    freed = 0
    for p in targets:
        n = size(p)
        freed += n
        print(f"{'would remove' if dry_run else 'removed'}: {p} ({human(n)})")
        if not dry_run:
            shutil.rmtree(p) if p.is_dir() and not p.is_symlink() else p.unlink()
    if not targets: print("nothing to remove")
    else: print(f"{'would free' if dry_run else 'freed'} {human(freed)}")


def run(args):
    data = paths.data_dir()
    if args.action == "list":
        rows = entries()
        if not rows: print(f"no caches in {data}"); return
        for p, used in rows:
            state = "unused" if used is None else "in use?" if used == "?" else f"in use ({used})"
            print(f"{human(size(p)):>10}  {p.relative_to(data).as_posix():<40} {state}")
    elif args.action == "prune":
        remove([p for p, used in entries() if used is None], args.dry_run)
    elif args.action == "clean":
        if args.wikis:
            cache = data / "cache"
            targets = [p for p in sorted(cache.iterdir()) if p.name.rsplit("-", 1)[0] in args.wikis] \
                if cache.is_dir() else []
        else:
            targets = [p for d in (data / "cache", paths.scribunto_dir()) if d.is_dir() for p in sorted(d.iterdir())]
        remove(targets, args.dry_run)


def main(argv):
    run(build_parser().parse_args(argv))


if __name__ == "__main__":
    main(sys.argv[1:])
