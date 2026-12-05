def ask_jarvis_ready_and_needs(extra_needed: str = "") -> str:
    q1 = "ஜார்விஸ்: ஆமா சார், நான் முழுசா தயாரா இருக்கேன்!"
    if extra_needed.strip():
        q2 = f"ஜார்விஸ்: எனக்கு இதுவும் வேணும் சார் — {extra_needed.strip()}. நீங்க ஓனரா சரி பண்ணிடுவீங்க!"
    else:
        q2 = "ஜார்விஸ்: இப்போ கொடுத்த 37 ஃபைல் செட்டப்பே எனக்குப் போதும் சார். இன்னும் எதுவும் தேவைப்பட்டா உங்ககிட்ட சொல்றேன், நீங்க ஓனரா சரி பண்ணிடுவீங்க!"
    return f"{q1}\n{q2}"

print(ask_jarvis_ready_and_needs())
