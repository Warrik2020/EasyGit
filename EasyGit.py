import subprocess
import sys
from pathlib import Path

def run_git(*args, check=True):
    """Run a git command."""
    print(f"[RUNNING] git {' '.join(args)}")
    result = subprocess.run(["git", *args])
    if check and result.returncode != 0:
        sys.exit(result.returncode)

def run_sys(*args, check=True):
    """Run any system command (like ssh-keygen)."""
    print(f"[RUNNING] {' '.join(args)}")
    result = subprocess.run(args)
    if check and result.returncode != 0:
        sys.exit(result.returncode)

def configure_git():
    name = input("Enter your Git name: ").strip()
    email = input("Enter your Git email: ").strip()

    run_git("config", "--global", "user.name", name)
    run_git("config", "--global", "user.email", email)
    print("[OK] Git name/email set globally.")

def generate_ssh_key():
    ssh_dir = Path.home() / ".ssh"
    ssh_dir.mkdir(exist_ok=True)
    key_path = ssh_dir / "id_ed25519"

    if key_path.exists():
        print(f"[INFO] SSH key already exists at {key_path}")
        return key_path

    print("[INFO] Generating new SSH key...")
    run_sys("ssh-keygen", "-t", "ed25519", "-C", "git-access", "-f", str(key_path), "-N", "")
    return key_path

def print_ssh_instructions(key_path):
    """Print instructions to add key to GitHub/GitLab."""
    print("\n[INFO] SSH key generated.")
    with open(f"{key_path}.pub", "r") as pubkey:
        print("----- COPY THIS SSH PUBLIC KEY TO GITHUB/GITLAB -----")
        print(pubkey.read().strip())
        print("----------------------------------------------------")
    print("\nThen add this key to your Git hosting service:")
    print("GitHub: https://github.com/settings/keys")
    print("GitLab: https://gitlab.com/-/profile/keys\n")

def main():
    if len(sys.argv) < 2:
        print("""
easygit - Simplified Git Wrapper
Usage:
  easygit setup                 Configure git user & SSH key
  easygit remote <repo-url>     Set the remote origin to the input repository
  easygit clone <repo>          Clone a repo
  easygit init                  Initialize a repo
  easygit push [msg]            Add, commit (with msg), push
  easygit pull                  Pull latest changes
  easygit status                Show repo status
  easygit log                   Show a pretty commit log
  easygit new <branch>          Create and switch to a branch
  easygit switch <branch>       Switch branches
  easygit merge <branch>        Merge a branch into current
  easygit stash                 Stash changes
  easygit pop                   Pop stash
""")
        return

    cmd = sys.argv[1]

    if cmd == "setup":
        configure_git()
        key_path = generate_ssh_key()
        print_ssh_instructions(key_path)
    elif cmd == "remote":
        if len(sys.argv) < 3:
            print("Usage: g remote <repo-url>")
            return
        repo_url = sys.argv[2]
        run_git("remote", "add", "origin", repo_url)
        run_git("branch", "-M", "main")
        run_git("push", "-u", "origin", "main")
    elif cmd == "clone":
        if len(sys.argv) < 3:
            print("Usage: g clone <repo-url>")
            return
        run_git("clone", sys.argv[2])
    elif cmd == "init":
        run_git("init")
    elif cmd == "push":
        message = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else "update"
        run_git("add", ".")
        run_git("commit", "-m", message)
        run_git("push")
    elif cmd == "pull":
        run_git("pull")
    elif cmd == "status":
        run_git("status")
    elif cmd == "log":
        run_git("log", "--oneline", "--graph", "--decorate")
    elif cmd == "new":
        if len(sys.argv) < 3:
            print("Usage: easygit new <branch>")
            return
        run_git("checkout", "-b", sys.argv[2])
    elif cmd == "switch":
        if len(sys.argv) < 3:
            print("Usage: easygit switch <branch>")
            return
        run_git("checkout", sys.argv[2])
    elif cmd == "merge":
        if len(sys.argv) < 3:
            print("Usage: easygit merge <branch>")
            return
        run_git("merge", sys.argv[2])
    elif cmd == "stash":
        run_git("stash")
    elif cmd == "pop":
        run_git("stash", "pop")
    else:
        print(f"Unknown command: {cmd}")

if __name__ == "__main__":
    main()
