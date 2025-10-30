from flask import Flask, render_template, request, jsonify
import os
import subprocess
from datetime import datetime

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/create-file", methods=["POST"])
def create_file():
    data = request.get_json()
    file_path = data.get("path")

    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write("")  # create empty file

        # Initialize git repo if missing
        repo_dir = os.path.dirname(file_path)
        if not os.path.exists(os.path.join(repo_dir, ".git")):
            subprocess.run(["git", "init"], cwd=repo_dir)

        return jsonify({"status": "created", "message": f"File created at {file_path}"})
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route("/read-file", methods=["POST"])
def read_file():
    data = request.get_json()
    file_path = data.get("path")

    try:
        if not os.path.exists(file_path):
            return jsonify({"error": "File not found at given path."})

        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        return jsonify({"content": content})
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route("/file-updated", methods=["POST"])
def file_updated():
    data = request.get_json()
    file_path = data.get("path")
    content = data.get("content", "")

    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

        repo_dir = os.path.dirname(file_path)
        if not os.path.exists(os.path.join(repo_dir, ".git")):
            subprocess.run(["git", "init"], cwd=repo_dir)

        subprocess.run(["git", "add", file_path], cwd=repo_dir)
        commit_msg = f"Auto commit at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        subprocess.run(["git", "commit", "-m", commit_msg], cwd=repo_dir)

        return jsonify({"status": "saved", "message": "File saved and committed successfully."})
    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == "__main__":
    app.run(debug=True)
