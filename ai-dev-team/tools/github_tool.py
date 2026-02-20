import os
import git
import shutil
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

REPO_URL = os.getenv("GITHUB_REPO_URL")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_USERNAME = os.getenv("GITHUB_USERNAME")
LOCAL_PATH = "./website"


# ==========================================================
# AUTH URL
# ==========================================================

def get_auth_url():
    if not REPO_URL:
        raise Exception("❌ GITHUB_REPO_URL not set in .env")

    return REPO_URL.replace(
        "https://",
        f"https://{GITHUB_USERNAME}:{GITHUB_TOKEN}@"
    )


# ==========================================================
# SETUP REPO
# ==========================================================

def setup_repo():
    path = Path(LOCAL_PATH)

    if not path.exists():
        print("🔄 Cloning repo...")
        git.Repo.clone_from(get_auth_url(), LOCAL_PATH)
        return git.Repo(LOCAL_PATH)

    try:
        repo = git.Repo(LOCAL_PATH)
    except git.exc.InvalidGitRepositoryError:
        print("⚠ Not a valid git repo. Re-cloning...")
        shutil.rmtree(LOCAL_PATH)
        git.Repo.clone_from(get_auth_url(), LOCAL_PATH)
        return git.Repo(LOCAL_PATH)

    print("🔄 Pulling latest changes...")

    print("🔄 Pulling latest changes...")

    try:
        with repo.remotes.origin.config_writer as cw:
            cw.set("url", get_auth_url())

        # Only pull if remote has commits
        if repo.remotes.origin.refs:
            repo.remotes.origin.pull()
        else:
            print("ℹ Remote is empty. Skipping pull.")

    except Exception as e:
        print("ℹ Pull skipped (likely empty repo).")

    return repo


# ==========================================================
# COMMIT & PUSH (SAFE VERSION)
# ==========================================================

def commit_and_push(files: list, message: str):
    if not files:
        print("⚠ No files to commit.")
        return

    repo = git.Repo(LOCAL_PATH)

    try:
        with repo.remotes.origin.config_writer as cw:
            cw.set("url", get_auth_url())

        # Stage files
        repo.index.add(files)

        # If nothing changed
        if not repo.is_dirty(untracked_files=True):
            print("⚠ No changes detected. Skipping commit.")
            return

        # Commit first
        repo.index.commit(f"🤖 Agent: {message}")

        # Now safely pull with rebase
        print("🔄 Rebasing with remote...")
        repo.git.pull("--rebase", "origin", "main")

        # Push
        print("🚀 Pushing to GitHub...")
        repo.git.push("origin", "main")

        print(f"✅ Successfully committed & pushed: {message}")

    except Exception as e:
        print("❌ Commit/Push failed:", e)
# ==========================================================
# LIST FILES
# ==========================================================
def list_website_files():
    path = Path(LOCAL_PATH)

    if not path.exists():
        return []

    ALLOWED_EXTENSIONS = (".html", ".css", ".js", ".json", ".md", ".txt")

    return [
        str(f.relative_to(LOCAL_PATH))
        for f in path.rglob("*")
        if (
            f.is_file()
            and f.suffix.lower() in ALLOWED_EXTENSIONS
            and ".git" not in f.parts   # 🚀 THIS LINE FIXES EVERYTHING
        )
    ]