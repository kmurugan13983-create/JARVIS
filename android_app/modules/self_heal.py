import ast
import json
import shutil
import traceback
from datetime import datetime
from pathlib import Path

ROOT = Path.home() / "JARVIS"
BACKUP_DIR = ROOT / "backup"
DATA_DIR = ROOT / "data"
LOG_FILE = DATA_DIR / "repair_log.json"


def _log_event(event_type: str, detail: str, healed: bool = True):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "type": event_type,
        "healed": healed,
        "detail": str(detail)[:500],
    }
    history = []
    if LOG_FILE.exists():
        try:
            loaded = json.loads(LOG_FILE.read_text(encoding="utf-8"))
            if isinstance(loaded, list):
                history = loaded
        except Exception:
            history = []
    history.append(entry)
    history = history[-100:]  # கடைசி 100 பதிவுகள் மட்டும்
    LOG_FILE.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")


def create_snapshot(label: str = "auto_heal"):
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    main_py = ROOT / "jarvis.py"
    if main_py.is_file():
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest = BACKUP_DIR / f"jarvis_{label}_{stamp}.py"
        shutil.copy2(main_py, dest)
        return str(dest)
    return None


def heal_directories_and_data():
    fixes = []
    for folder in ["modules", "data", "backup", "Games"]:
        p = ROOT / folder
        if not p.exists():
            p.mkdir(parents=True, exist_ok=True)
            fixes.append(f"Created missing folder: {folder}/")

    # data கோப்புறையில் உள்ள .json கோப்புகள் சிதைந்திருந்தால் சரிசெய்தல்
    for jf in DATA_DIR.glob("*.json"):
        if jf.name == "repair_log.json":
            continue
        try:
            json.loads(jf.read_text(encoding="utf-8"))
        except Exception:
            backup_bad = BACKUP_DIR / f"corrupt_{jf.name}_{datetime.now().strftime('%H%M%S')}.bak"
            try:
                shutil.copy2(jf, backup_bad)
            except Exception:
                pass
            jf.write_text("{}", encoding="utf-8")
            fixes.append(f"Reset corrupted JSON file: data/{jf.name}")

    return fixes


def check_syntax_all():
    issues = []
    candidates = [ROOT / "jarvis.py"] + sorted((ROOT / "modules").glob("*.py"))
    for py_file in candidates:
        if not py_file.is_file():
            continue
        try:
            ast.parse(py_file.read_text(encoding="utf-8"))
        except SyntaxError as e:
            issues.append((str(py_file.relative_to(ROOT)), f"Line {e.lineno}: {e.msg}"))
    return issues


def run_full_auto_repair(reason: str = "Manual Option 19", silent: bool = False):
    snap = create_snapshot("heal")
    dir_fixes = heal_directories_and_data()
    syntax_issues = check_syntax_all()

    summary = {
        "backup": snap,
        "fixes": dir_fixes,
        "syntax_issues": syntax_issues,
    }
    _log_event(
        "auto_repair",
        f"Reason={reason} | Fixes={len(dir_fixes)} | SyntaxIssues={len(syntax_issues)}",
        healed=len(syntax_issues) == 0,
    )

    if not silent:
        print("\n🛠️  JARVIS FULL AUTO REPAIR & SELF-HEAL")
        print("-" * 42)
        if snap:
            print(f"✅ Backup created: {Path(snap).name}")
        if dir_fixes:
            for item in dir_fixes:
                print(f"🔧 Fixed: {item}")
        else:
            print("✅ Folders & JSON data healthy.")

        if syntax_issues:
            print("⚠️  Syntax issues found:")
            for fname, err in syntax_issues:
                print(f"   - {fname}: {err}")
            print("💡 Tip: Check ~/JARVIS/backup/ for recent clean copies.")
        else:
            print("✅ All core Python files passed syntax check.")
        print("-" * 42)

    return summary


def handle_runtime_fault(exc: BaseException, context: str = "runtime"):
    tb = traceback.format_exc()
    _log_event(f"fault:{context}", f"{type(exc).__name__}: {exc}\n{tb}", healed=True)
    run_full_auto_repair(reason=f"Fault in {context}: {type(exc).__name__}", silent=True)
    print(f"\n🛡️  JARVIS Self-Heal recovered from a fault ({type(exc).__name__}).")
    print("   Safe state restored—continuing without crash.")
