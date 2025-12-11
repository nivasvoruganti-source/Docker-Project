from flask import Flask, request, jsonify, render_template
import subprocess, tempfile, os, uuid

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/run", methods=["POST"])
def run_code():
    data = request.get_json() or {}
    code = data.get("code", "")
    if len(code) > 5000:
        return jsonify({"output": "", "error": "Code too long"}), 400

    tmpdir = tempfile.mkdtemp()
    script = os.path.join(tmpdir, "script.py")
    with open(script, "w", encoding="utf-8") as f:
        f.write(code)

    cmd = ["python3", script]
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=10)
    except subprocess.TimeoutExpired:
        return jsonify({"output":"", "error":"Execution timed out after 10s"})
    finally:
        try:
            os.remove(script); os.rmdir(tmpdir)
        except: pass

    if p.returncode != 0:
        return jsonify({"output": p.stdout, "error": p.stderr})
    return jsonify({"output": p.stdout})

