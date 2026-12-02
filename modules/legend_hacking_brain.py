
FEATURE_NUMBER = 37
FEATURE_NAME = "Hacking Knowledge & Hacking Build"

KNOWLEDGE = {
    "phone_security": ["Android security", "App permissions", "Device updates"],
    "camera_security": ["Camera permissions", "Camera privacy"],
    "network_security": ["WiFi security", "Router password safety"],
    "web_security": ["HTTPS", "Phishing awareness", "Password safety"],
    "system_security": ["File permissions", "Python syntax audit"],
    "ethical_red_team": ["Authorized security testing only"],
    "blue_team": ["Defensive monitoring", "Incident response"],
    "ai_security": ["AI privacy", "Prompt injection awareness"],
    "build_engineering": ["Safe local Python tool generation"]
}

VOICE_COMMANDS = {
    "knowledge": ["hacking knowledge", "cyber security", "security tips"],
    "audit": ["security audit", "check python files"]
}

def get_knowledge():
    return KNOWLEDGE

def search_knowledge(query):
    q = str(query).lower()
    results = {}
    for category, topics in KNOWLEDGE.items():
        matches = [x for x in topics if q in x.lower()]
        if q in category.lower():
            matches = list(topics)
        if matches:
            results[category] = matches
    return results

def voice_route(command):
    q = str(command).lower()
    if any(x in q for x in VOICE_COMMANDS["audit"]):
        return {"feature": 37, "action": "security_audit"}
    return {"feature": 37, "action": "knowledge"}

def build_tool(name, output_dir="data/legend_hacking_lab"):
    allowed = ("security_audit.py", "permission_audit.py")
    if name not in allowed:
        return {"status": "REJECTED"}
    root = os.path.realpath(os.getcwd())
    target = os.path.realpath(os.path.join(root, output_dir))
    if os.path.commonpath((root, target)) != root:
        return {"status": "REJECTED"}
    os.makedirs(target, exist_ok=True)
    if name == "security_audit.py":
        lines = [
            "import os, ast",
            "count = 0",
            "errors = 0",
            "for base, dirs, files in os.walk(os.getcwd()):",
            " dirs[:] = [d for d in dirs if d not in (' .git', '__pycache__', 'venv')]",
            " for filename in files:",
            "  if filename.endswith('.py'):",
            "   count += 1",
            "   try:",
            "    with open(os.path.join(base, filename), encoding='utf-8') as f: ast.parse(f.read())",
            "   except Exception as e:",
            "    errors += 1",
            "    print('SYNTAX ISSUE:', filename, e)",
            "print('Files:', count, 'Errors:', errors)"
        ]
    else:
        lines = [
            "import os, stat",
            "for path in ('jarvis.py', 'modules', 'android_app', 'data'):",
            " if os.path.exists(path):",
            "  print(path, oct(stat.S_IMODE(os.stat(path).st_mode)))",
            "print('Audit only; no changes made.')"
        ]
    path = os.path.join(target, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    ast.parse(open(path, encoding="utf-8").read())
    return {"status": "CREATED", "path": path, "syntax": "PASS"}

def run_feature(command, authorized=False):
    result = voice_route(command)
    if result["action"] == "security_audit" and not authorized:
        result["status"] = "AUTHORIZATION_REQUIRED"
    else:
        result["results"] = search_knowledge(command)
        result["status"] = "READY"
    return result

def status():
    return {
        "feature": FEATURE_NUMBER,
        "name": FEATURE_NAME,
        "knowledge_categories": len(KNOWLEDGE),
        "voice_commands": len(VOICE_COMMANDS),
        "status": "MODULE_READY"
    }
