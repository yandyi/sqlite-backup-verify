import argparse
import hashlib
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from sqlite3backup import backup_database


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def verify(path):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise ValueError("数据库完整性检查失败")
        return db.execute("SELECT count(*) FROM sqlite_master WHERE type='table'").fetchone()[0]


def snapshot(source, output):
    if not source.is_file() or not source.stat().st_size:
        raise ValueError("源库不存在或文件为空")
    output.mkdir(parents=True, exist_ok=True)
    target = output / uuid4().hex
    with TemporaryDirectory(dir=output) as tmp:
        path = Path(tmp) / "snapshot.db"
        backup_database(source, path)
        manifest = {"tables": verify(path), "sha256": digest(path), "bytes": path.stat().st_size}
        (path.parent / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        path.parent.rename(target)
    return target


def validate(folder):
    path = folder / "snapshot.db"
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if digest(path) != manifest["sha256"] or verify(path) != manifest["tables"]:
        raise ValueError("备份与清单不符")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="生成或复核数据库快照")
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("create")
    create.add_argument("source", type=Path)
    create.add_argument("output", type=Path)
    commands.add_parser("verify").add_argument("folder", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "create":
            print(snapshot(args.source, args.output))
        else:
            validate(args.folder)
            print("备份校验通过")
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"操作失败 {error}\n")
