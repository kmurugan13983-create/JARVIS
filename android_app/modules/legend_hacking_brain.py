import os
import ast
import re

FEATURE_NUMBER = 37
FEATURE_NAME = "Hacking Knowledge & Hacking Build"

KNOWLEDGE_TOPICS = [
    "Android security fundamentals",
    "Android app permissions",
    "Android application sandbox",
    "Android security updates",
    "Android debugging security",
    "Android data protection",
    "Android storage security",
    "Android backup security",
    "Android app signing",
    "Android secure configuration",
    "Camera permission security",
    "Microphone permission security",
    "Location permission security",
    "Camera privacy protection",
    "Authorized IP camera security",
    "ONVIF security fundamentals",
    "RTSP security fundamentals",
    "CCTV network protection",
    "Camera firmware updates",
    "Camera access logging",
    "WiFi encryption fundamentals",
    "Router security configuration",
    "WPA2 and WPA3 security",
    "Router firmware updates",
    "Guest WiFi isolation",
    "Network segmentation",
    "DNS security",
    "DHCP security",
    "Firewall fundamentals",
    "Network access control",
    "TCP and UDP fundamentals",
    "IP address fundamentals",
    "Subnetting fundamentals",
    "MAC address concepts",
    "Port security concepts",
    "Network traffic analysis",
    "Packet capture fundamentals",
    "TLS and HTTPS security",
    "Certificate validation",
    "Secure DNS concepts",
    "Phishing detection",
    "Email security",
    "Password security",
    "Multi-factor authentication",
    "Passkey security",
    "Credential storage safety",
    "Password manager security",
    "Social engineering awareness",
    "Web session security",
    "Cookie security",
    "SQL injection prevention",
    "Cross-site scripting prevention",
    "CSRF protection",
    "Input validation",
    "Output encoding",
    "API authentication",
    "API authorization",
    "API rate limiting",
    "Secure HTTP headers",
    "Web application security testing",
    "Python syntax auditing",
    "Python dependency security",
    "Python file permissions",
    "Python secure coding",
    "Python exception handling",
    "Python input validation",
    "Python code review",
    "Local file integrity",
    "Secure configuration management",
    "Git secret protection",
    "Environment variable security",
    "Backup integrity checks",
    "Log monitoring",
    "Security event detection",
    "Incident response fundamentals",
    "Malware awareness",
    "Ransomware prevention",
    "Endpoint protection",
    "Device hardening",
    "Least privilege principle",
    "Access control models",
    "Encryption fundamentals",
    "Public key cryptography",
    "Hashing fundamentals",
    "Digital signatures",
    "Secure key management",
    "Vulnerability management",
    "Patch management",
    "Authorized security assessments",
    "Ethical hacking methodology",
    "Rules of engagement",
    "Responsible vulnerability disclosure",
    "Security risk assessment",
    "Threat modeling",
    "AI privacy protection",
    "AI prompt injection awareness",
    "AI data security",
    "Cloud security fundamentals",
    "Container security fundamentals",
    "Secure software build engineering"
]

KNOWLEDGE = {
    f"knowledge_{i + 1:03d}": [topic]
    for i, topic in enumerate(KNOWLEDGE_TOPICS)
}

VOICE_COMMANDS = {
    "knowledge": [
        "hacking knowledge",
        "cyber security",
        "security tips"
    ],
    "audit": [
        "security audit",
        "check python files",
        "audit my project"
    ],
    "camera": [
        "camera security",
        "camera privacy",
        "check my camera security"
    ],
    "network": [
        "network security",
        "wifi security"
    ],
    "android": [
        "android security",
        "phone security"
    ],
    "web": [
        "web security",
        "website security"
    ],
    "python": [
        "python security",
        "code security"
    ],
    "password": [
        "password security",
        "account security"
    ],
    "privacy": [
        "privacy check",
        "privacy security"
    ],
    "defense": [
        "defensive security",
        "protection mode"
    ]
}

MODE_SETTINGS = {
    "mode": "SAFE_DEFENSIVE",
    "configured": True,
    "idle_status": "READY"
}


def normalize(value):
    value = str(value).lower().replace("_", " ").replace("-", " ")
    return re.sub(r"\s+", " ", value).strip()


def get_knowledge():
    return KNOWLEDGE


def search_knowledge(query):
    q = normalize(query)
    results = {}

    if not q:
        return {}

    for category, topics in KNOWLEDGE.items():
        matches = [
            topic for topic in topics
            if q in normalize(topic)
        ]
        if matches:
            results[category] = matches

    return results


def voice_route(command):
    q = normalize(command)

    for action, phrases in VOICE_COMMANDS.items():
        if any(normalize(phrase) in q for phrase in phrases):
            return {
                "feature": 37,
                "action": action
            }

    return {
        "feature": 37,
        "action": "knowledge"
    }


def status():
    return {
        "feature": FEATURE_NUMBER,
        "name": FEATURE_NAME,
        "knowledge_categories": len(KNOWLEDGE),
        "knowledge_items": len(KNOWLEDGE_TOPICS),
        "voice_commands": len(VOICE_COMMANDS),
        "voice_command_groups": list(VOICE_COMMANDS.keys()),
        "mode_settings": MODE_SETTINGS,
        "status": "MODULE_READY"
    }


def run_feature(command, authorized=False):
    route = voice_route(command)
    action = route["action"]

    if action == "audit" and not authorized:
        return {
            **route,
            "status": "AUTHORIZATION_REQUIRED"
        }

    if action == "camera":
        return {
            **route,
            "status": "READY",
            "message": "Authorized camera security checks only"
        }

    if action in ("network", "android", "web", "python",
                  "password", "privacy", "defense"):
        return {
            **route,
            "status": "READY",
            "results": search_knowledge(command)
        }

    return {
        **route,
        "status": "READY",
        "results": search_knowledge(command)
    }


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
            " dirs[:] = [d for d in dirs if d not in ('.git', '__pycache__', 'venv')]",
            " for filename in files:",
            "  if filename.endswith('.py'):",
            "   count += 1",
            "   try:",
            "    with open(os.path.join(base, filename), encoding='utf-8') as f:",
            "     ast.parse(f.read())",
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

    with open(path, encoding="utf-8") as f:
        ast.parse(f.read())

    return {
        "status": "CREATED",
        "path": path,
        "syntax": "PASS"
    }
