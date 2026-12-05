from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"
DATA.mkdir(exist_ok=True)
KNOWLEDGE=FEATURES={'01_TEXT_AI': 'Question answering and reasoning', '02_VOICE_AI': 'Speech and voice interaction', '03_AI_PROVIDER': 'AI provider selection', '04_INTERNET_SEARCH': 'Search and verification', '05_ANDROID_CONTROL': 'Android device control', '06_GAMING_SUPER_BRAIN': 'Gaming knowledge', '07_YOUTUBE_CREATOR': 'YouTube creation knowledge', '08_LONG_TERM_MEMORY': 'Memory management', '09_DIAGNOSTICS': 'System diagnostics', '10_OFFLINE_MODE': 'Offline operation', '11_EXIT': 'Safe shutdown', '12_INFINITY_LEGENDARY': 'Advanced reasoning', '13_AUTO_GAME_CREATOR': 'Game development', '14_UNIVERSAL_AUTO_GAMING': 'Gameplay automation', '15_VOICE_SYSTEM_CONTROL': 'Voice device control', '16_PHONE_TRACKER': 'Phone and call knowledge', '17_AUTO_ENGINE_INSTALLER': 'Engine installation', '18_ADVANCED_FEATURES': 'Advanced integrations', '19_APP_CONTROL': 'App control', '20_ANDROID_APP_CREATOR': 'Android app development', '21_APP_INSTALL_MANAGER': 'App installation', '22_ACCOUNT_MANAGEMENT': 'Account workflows', '23_AI_MULTI_BRAIN': 'AI model coordination', '24_COMMAND_ROUTER': 'Intent routing', '25_ERROR_DETECTOR': 'Error diagnosis', '26_BUILD_ANALYZER': 'APK build analysis', '27_SELF_LEARNING': 'Knowledge learning', '28_NOTIFICATIONS': 'Notification workflows', '29_FILE_STORAGE': 'File and storage operations', '30_SECURITY': 'Security and permissions', '31_BACKUP_RESTORE': 'Backup and restore', '32_TASK_AUTOMATION': 'Task automation'}
ALIASES={k.lower().replace("_"," "):k for k in KNOWLEDGE}
ALIASES.update({"create app":"20_ANDROID_APP_CREATOR","gaming":"06_GAMING_SUPER_BRAIN","app control":"19_APP_CONTROL"})
def route(command):
    s=str(command).lower()
    for a,k in ALIASES.items():
        if a in s:return k
    return "12_INFINITY_LEGENDARY"
def think(feature,task,context=None):
    k=feature if feature in KNOWLEDGE else route(feature)
    return {"brain":"JARVIS SHARED INTELLIGENT BRAIN","feature":k,"knowledge":KNOWLEDGE[k],"task":str(task),"context":context or {},"status":"PLAN_READY"}
def process_command(command,context=None):
    return think(route(command),command,context)
def all_features():return dict(KNOWLEDGE)
def remember(topic,information):
    p=DATA/"main_brain_knowledge.json"
    try:d=json.loads(p.read_text(encoding="utf-8"))
    except Exception:d=[]
    d.append({"topic":str(topic),"information":str(information)})
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding="utf-8")
    return True
