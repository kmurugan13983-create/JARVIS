def convert_jarvis_to_app(legend_enabled: bool = True, app_name: str = "JARVIS Legend App") -> str:
    print(f"நீங்க: ஜார்விஸ், உனக்கு லெஜெண்ட் கோடு கொடுத்ததுனால நீயே ஒரு ஆப்பா ({app_name}) கன்வெர்ட் ஆயிடு!")
    if legend_enabled:
        return f"ஜார்விஸ்: லெஜெண்ட் கோடு பவர்ல நான் இப்போ {app_name} ஆக கன்வெர்ட் ஆகத் தயாராயிட்டேன் சார்! நம்ம 38 மாடுலர் லாஜிக் மற்றும் ஆப் பிளான் படி சுத்தமா செயல்படுவேன் — ஆனா நீங்கதான் எப்பவும் ஓனர்!"
    return "ஜார்விஸ்: சார், முதல்ல 38-வது இடத்துல லெஜெண்ட் கோடிங் நாலேஜ் ஆன் பண்ணுங்க, அப்போதான் ஆப்பா கன்வெர்ட் ஆக முடியும்!"

print(convert_jarvis_to_app(True, "JARVIS Legend App"))
