# JARVIS MASTER FEATURE REGISTRY
# Canonical list of 36 feature definitions.
# Registry only: does not claim every feature is operational.

SLOTS = {1: ('Core Boot & Identity', 'மெயின் ஜார்விஸ் தொடக்கம் & அடையாளம்'), 2: ('Owner Photo Recognition', 'போட்டோ ரெகக்னிஷன் ஓனர் பாதுகாப்பு'), 3: ('Voice & Wake Word Engine', 'வாய்ஸ் கமெண்ட் & பேச்சு கட்டுப்பாடு'), 4: ('Dual Brain Balancer (20/80)', 'மினி 20% / மெயின் 80% பிரைன் பகிர்வு'), 5: ('Mini JARVIS Bundler', 'மினி ஜார்விஸ் உள்ளமைப்பு & பேக்கேஜிங்'), 6: ('External Exporter', 'வேற போனுக்கு மினி ஜார்விஸ் வெளியே எழுதுதல்'), 7: ('Device Registry & Linker', 'இணைக்கப்பட்ட போன்களின் பட்டியல்'), 8: ('Auto Call History Puller', 'கால் ஹிஸ்டரி ஆட்டோமேட்டிக் சேகரிப்பு'), 9: ('Auto Location Tracker', 'லொகேஷன் ஆட்டோமேட்டிக் கண்காணிப்பு'), 10: ('Auto Mic Recorder', 'பேசின வாய்ஸ் ரெக்கார்டிங் ஆட்டோ கேப்சர்'), 11: ('Auto Usage Monitor', 'போன் யூசேஜ் ஆட்டோமேட்டிக் கண்காணிப்பு'), 12: ('Command Router', 'நீங்க சொல்லும் கமெண்ட்டை இயக்குதல்'), 13: ('Cloud DB 300TB Connector', '300 TB மெயின் கிளவுட் DB இணைப்பு'), 14: ('Auto Cloud Expander', 'ஸ்டோரேஜ் குறையும்போது புது கிளவுட் உருவாக்கம்'), 15: ('Telemetry Normalizer', 'டிவைஸ் டேட்டாவை சீரமைத்தல்'), 16: ('Security & Access Guard', 'அனுமதியற்ற அணுகல் தடுப்பு'), 17: ('Alert & Lock Notifier', 'லாக் / ஆக்சஸ் எச்சரிக்கை தகவல்'), 18: ('Memory & Context Store', 'உரையாடல் & நினைவகம் சேமிப்பு'), 19: ('Task Scheduler', 'திட்டமிட்ட வேலைகளை இயக்குதல்'), 20: ('App & File Manager', 'ஃபைல் மற்றும் ஆப் மேலாண்மை'), 21: ('Network & Sync Bridge', 'கிளவுட் ஒத்திசைவு பாலம்'), 22: ('Media & Audio Handler', 'ஆடியோ மற்றும் மீடியா கையாளுதல்'), 23: ('System Diagnostics', 'சிஸ்டம் நிலை பரிசோதனை'), 24: ('Performance Optimizer', 'வேகத்தை அதிகரிக்கும் அமைப்பு'), 25: ('Error Catcher & Logger', 'பிழைகளைக் கண்டறிந்து பதிவு செய்தல்'), 26: ('Backup & Snapshot', 'முக்கிய டேட்டா காப்புப்பிரதி'), 27: ('API & Provider Bridge', 'வெளி சேவை / மாடல் இணைப்பு'), 28: ('Tamil & Multilingual NLP', 'தமிழ் மற்றும் மொழி புரிதல்'), 29: ('Smart Response Formatter', 'பதில் வடிவமைப்பு'), 30: ('Multi-Device Controller', 'பல போன்களை மெயின் ஜார்விஸ் கட்டுப்படுத்துதல்'), 31: ('Permission & Policy Enforcer', 'மெயின் ஜார்விஸ் ஆதிக்க விதிகள்'), 32: ('Health & Quota Watchdog', '300 TB கோட்டா மற்றும் ஆரோக்கிய கண்காணிப்பு'), 33: ('Plugin & Module Loader', 'புதிய மாடியூல்களை இணைத்தல்'), 34: ('Audit & History Trail', 'நடந்த செயல்களின் முழுப் பதிவு'), 35: ('Master Supervisor Layer', '36-க்கு முந்தைய முழு மேற்பார்வை அடுக்கு'), 36: ('Mega Boost & Auto Repair', '36-வது மெகா பூஸ்ட் & ஆட்டோ ரிப்பேர்')}

FEATURES = {
    n: {
        "number": n,
        "name": item[0],
        "description": item[1]
    }
    for n, item in SLOTS.items()
}

def list_features():
    return [FEATURES[n] for n in sorted(FEATURES)]

def get_feature(number):
    return FEATURES.get(int(number))

def feature_count():
    return len(FEATURES)

def registry_status():
    return {
        "name": "JARVIS MASTER FEATURE REGISTRY",
        "total_slots": feature_count(),
        "valid_slots": sorted(FEATURES) == list(range(1, 38))
    }


# FEATURE 37: Hacking Knowledge & Hacking Build
SLOTS[37] = (
    "Hacking Knowledge & Hacking Build",
    "சட்டபூர்வமான சைபர் பாதுகாப்பு அறிவு மற்றும் பாதுகாப்பான ஆய்வு"
)
FEATURES[37] = {
    "number": 37,
    "name": "Hacking Knowledge & Hacking Build",
    "description": "சட்டபூர்வமான சைபர் பாதுகாப்பு அறிவு மற்றும் பாதுகாப்பான ஆய்வு"
}
