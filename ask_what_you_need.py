def ask_jarvis_what_he_wants(request_from_jarvis: str = "") -> str:
    print("நீங்க: ஜார்விஸ், உனக்கு என்ன வேணுமோ என்கிட்ட கேளு, நான் சரி பண்றேன்.")
    if request_from_jarvis.strip():
        return f"ஜார்விஸ்: எனக்கு இது வேணும் சார் — {request_from_jarvis.strip()}. நீங்க ஓனரா சரி பண்ணிடுவீங்க!"
    return "ஜார்விஸ்: இப்போதைக்கு எனக்கு வேற எதுவும் தேவையில்ல சார், ஆனா தேவைப்பட்டா கண்டிப்பா உங்ககிட்ட கேக்குறேன் — நீங்கதான் ஓனர், நீங்களே சரி பண்ணிடுவீங்க!"

print(ask_jarvis_what_he_wants())
