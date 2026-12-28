"""
Publish the project to a Hugging Face Space: the API and the dashboard, as in Docker.

  pip install huggingface_hub
  hf auth login                                       # token with "write" access
  python -m scripts.deploy_hf YOUR_NAME/smart-expense-classifier

The Groq key in .env is saved in the Space as a private secret, never uploaded as a file.
Without a key there, add GROQ_API_KEY in the Space: Settings > Variables and secrets > New secret.

Docker Spaces need a paid account, so this uses Gradio with the free ZeroGPU hardware (huggingface/app.py).
With a paid account, add --docker to upload the Dockerfile instead.
Add --folder to only build the upload folder, huggingface/upload, and look at it.
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UPLOAD = ROOT / "huggingface" / "upload"
# .env is not here on purpose: it holds the real key.
FREE = ["api", "src", "models", "dashboard/dist"]
DOCKER = ["Dockerfile", ".dockerignore", "api", "src", "models", "dashboard/src", "dashboard/index.html",
          "dashboard/package.json", "dashboard/package-lock.json", "dashboard/vite.config.js"]


def build_folder(docker: bool):
    if not docker:
        if not (ROOT / "dashboard/node_modules").exists():
            subprocess.run("npm ci", shell=True, check=True, cwd=ROOT / "dashboard")
        subprocess.run("npm run build", shell=True, check=True, cwd=ROOT / "dashboard")
    shutil.rmtree(UPLOAD, ignore_errors=True)
    for name in DOCKER if docker else FREE:
        source, target = ROOT / name, UPLOAD / name
        if source.is_dir():
            shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__", ".env*"))
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(source, target)
    if docker:
        shutil.copy(ROOT / "docs/huggingface_space.md", UPLOAD / "README.md")
    else:
        shutil.copy(ROOT / "huggingface/app.py", UPLOAD)
        shutil.copy(ROOT / "huggingface/README.md", UPLOAD)
        # Hugging Face installs Gradio, FastAPI and uvicorn itself
        (UPLOAD / "requirements.txt").write_text(
            "\n".join(line for line in (ROOT / "api/requirements.txt").read_text(encoding="utf-8").splitlines()
                      if line.startswith(("scikit-learn", "numpy", "joblib", "groq", "python-dotenv"))) + "\n",
            encoding="utf-8")


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    docker, only_folder = "--docker" in sys.argv, "--folder" in sys.argv
    if not only_folder and (len(names) != 1 or "/" not in names[0]):
        sys.exit(__doc__)
    build_folder(docker)
    if only_folder:
        print(f"Ready in {UPLOAD}")
        return
    from huggingface_hub import HfApi

    repo, api = names[0], HfApi()
    if docker:
        api.create_repo(repo, repo_type="space", space_sdk="docker", exist_ok=True)
    elif not api.repo_exists(repo, repo_type="space"):
        api.create_repo(repo, repo_type="space", space_sdk="gradio", space_hardware="zero-a10g")
    api.upload_folder(repo_id=repo, repo_type="space", folder_path=UPLOAD, commit_message="Update the project")
    import os
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
    key = os.getenv("GROQ_API_KEY", "").strip()
    if key:
        api.add_space_secret(repo, "GROQ_API_KEY", key)  # private: only the Space can read it
        print("GROQ_API_KEY saved as a secret in the Space.")
    else:
        print("No GROQ_API_KEY in .env: the Space runs without the LLMs.")
    print(f"Uploaded. Watch the build at https://huggingface.co/spaces/{repo}")


if __name__ == "__main__":
    main()
