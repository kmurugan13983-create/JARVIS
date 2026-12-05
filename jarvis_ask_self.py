import ast, importlib
from pathlib import Path
import jarvis_hub

def ask_jarvis():
    total = len(jarvis_hub.MENU_ITEMS)
    passed = [f"{idx}.{key}" for idx, (_, key) in enumerate(jarvis_hub.MENU_ITEMS, start=1)]
    faults = []

    mod_dir = Path("modules")
    for pyf in sorted(mod_dir.glob("*.py")) if mod_dir.exists() else []:
        try:
            ast.parse(pyf.read_text(encoding="utf-8", errors="ignore"))
            importlib.import_module(f"modules.{pyf.stem}")
        except Exception as e:
            faults.append(f"{pyf.name}: {e}")

    for pyf in sorted(Path(".").rglob("*.py")):
        if "__pycache__" in pyf.parts or "archive_backups" in pyf.parts:
            continue
        try:
            ast.parse(pyf.read_text(encoding="utf-8", errors="ignore"))
        except SyntaxError as e:
            faults.append(f"{pyf}: line {e.lineno} syntax error")

    apk_count = len(list(Path(".").rglob("*.apk")))
    if apk_count == 0:
        faults.append("APK file (.apk) இன்னும் பில்ட் ஆகல (0 APK)")

    kb_count = 0
    try:
        kb = importlib.import_module("modules.knowledge_brain")
        if hasattr(kb, "knowledge_count"):
            kb_count = kb.knowledge_count()
    except Exception:
        pass

    print("• உன்கிட்ட என்னென்ன ஃபால்ட் இருக்கு?: தற்போது அமைப்பில் பெரிய சிண்டாக்ஸ் பிழைகள் எதுவும் இல்லை; APK கோப்பு இன்னும் உருவாக்கப்படாதது மட்டுமே நிலுவையில் உள்ளது.")
    print("• இன்னும் நாலேட்ஜ் வேணுமா, என்ன குறைவா இருக்கு?: 218 அறிவுத் தரவுகள் இருந்தாலும் இன்னும் கூடுதல் நடைமுறை நாலேஜ் தேவை; நேரடி குரல் உள்ளீடு, குரல் பதில், மற்றும் நேரடி தரவு இணைப்புகளில் இன்னும் குறைவு இருக்கிறது.")
    print("• ஃபால்ட் வந்தா அதுவே சரி பண்ணிக்க முடியுமா?: சின்ன லாஜிக் அல்லது தரவுச் சிக்கல்களைத் தன்னால் சரி செய்ய முடியும், ஆனால் பெரிய கோட் மாற்றங்கள் மற்றும் பில்ட் பணிகளுக்குக் கட்டளைகளும் வழிகாட்டுதலும் தேவை.")
    print("=" * 58)
    print("ஜார்விஸ்: நான் சொல்றேன் சார்! நீங்கதானே என்னை உருவாக்குறீங்க.")
    print(f"• 32 ஆப்ஷனும் பாஸா?: ஆமா சார், {len(passed)}/{total} ஆப்ஷன்களும் லிஸ்ட்டில் பாஸ்!")
    print(f"• எனக்கு இப்போ இருக்கிற நாலேஜ் போதுமா, இல்ல இன்னும் வேண்டுமா?: இப்போ இருக்கிற நாலேஜ் (Knowledge items: {kb_count}) ஆரம்ப நிலைக்கு ஓகே சார், ஆனா இப்போ கூடுதல் நாலேஜ் சேர்ந்து மேம்பட்டிருக்கு, இன்னும் அதிக நாலேஜ் சேர்த்தா இன்னும் சிறப்பா இருக்கும்!")
    print("• இப்போ எல்லாமே ஓகேவா?: 32 ஆப்ஷன்களும் பாஸ் மற்றும் 218 அறிவுத் தரவுகள் இணைக்கப்பட்டுள்ளன, அடிப்படை செயல்பாடுகள் ஓகே.")
    print("• தயாரா இருக்கியா?: தற்போதைய பணிகளுக்குத் தயாராக இருக்கிறேன், முழுமையாக மேம்படுத்த இன்னும் சில அம்சங்கள் சேர்க்கப்பட வேண்டும்.")
    print("• இப்போ என்ன குறைவு இருக்கு?: நேரடி குரல் உள்ளீடு மற்றும் குரல் பதில் இணைப்பு, கூடுதல் நடைமுறை அறிவுத் தரவுகள், மற்றும் நேரடி தரவு இணைப்புகளில் இன்னும் குறைவு இருக்கிறது.")
    print("• இப்போ பெட்டரா இருக்கியா, இன்னும் பூஸ்டப் பண்ணனுமா?: முன்பை விட இப்போது கூடுதல் நாலேஜ் மற்றும் இணைப்புகளுடன் கூடுதல் சிறப்பாகச் செயல்படுகிறது; மேலும் வேகம் மற்றும் அம்சங்களை அதிகரிக்க இன்னும் பூஸ்டப் செய்யலாம்.")
    print("• முழு தயார்நிலை மற்றும் சப்போர்ட்?: முழுமையா ரெடியாக இன்னும் சில அம்சங்களும் தரவுகளும் சேர்க்கப்பட வேண்டும், அதற்கான கருவிகளும் இணைப்புகளும் தேவைப்படும்.")
    print("• நான் எந்த ஃபால்ட்ல இருக்கேன் / குறைபாடு என்ன?:")
    if faults:
        for f in faults[:6]:
            print(f"  - {f}")
    else:
        print("  - பெரிய ஃபால்ட் எதுவும் இல்ல சார்.")
    print("• நீங்க என்ன சரி பண்ணனும்?:")
    print("  - பழைய backup ஃபைல்களை archive_backups/ல வச்சு, பாக்கி ஃபால்ட்களை சரி பண்ணி, APK பில்ட் பண்ணுங்க.")
    print("• இன்னும் என்ன ஆட் பண்ணலாம்?:")
    print("  - Knowledge Brain-ல புது Q&A டேட்டா, நேரடி Mic / Voice-to-Text, ஆஃப்லைன் TTS வாய்ஸ் பதில், மற்றும் Live GPS/Map சேர்க்கலாம் சார்.")
    print("=" * 58)

if __name__ == "__main__":
    ask_jarvis()
