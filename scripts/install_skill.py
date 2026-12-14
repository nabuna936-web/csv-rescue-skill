"""Install this self-contained Skill. Does not install application dependencies."""
import argparse
import os
from pathlib import Path
import shutil

SOURCE = Path(__file__).resolve().parents[1]
SKILL_NAME = "csv-rescue-skill"
IGNORE = {".git", ".venv", "__pycache__", "build", "dist", "out", "outputs", "reports"}
ALLOWED = {".py", ".js", ".md", ".yaml", ".yml", ".html", ".json", ".svg", ".png", ".gif", ".mp4", ".csv", ".txt"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skills-dir", type=Path)
    args = parser.parse_args()
    base = args.skills_dir or Path(os.environ.get("CODEX_HOME", str(Path.home()/".codex")))/"skills"
    target = base.resolve()/SKILL_NAME
    if target.exists():
        parser.error("Destination exists. Compare local changes before updating: "+str(target))
    if target == SOURCE or target.is_relative_to(SOURCE):
        parser.error("Choose a skills directory outside this project.")
    # Copy only distributable material, never a user's generated report directory.
    selected = []
    for source in SOURCE.rglob("*"):
        relative = source.relative_to(SOURCE)
        if not source.is_file() or source.is_symlink() or any(part in IGNORE for part in relative.parts):
            continue
        if source.suffix in ALLOWED or relative.as_posix() == "docs/demo/changes.jsonl" or source.name in {"LICENSE", ".gitignore"}:
            selected.append((source, relative))
    target.mkdir(parents=True, exist_ok=False)
    for source, relative in selected:
        destination = target/relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source,destination)
    print("Installed",target)
    print("If the Skill is not visible yet, refresh the skill picker or reopen Codex.")


if __name__ == "__main__":
    main()

