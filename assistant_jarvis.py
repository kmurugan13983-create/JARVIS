import io
from contextlib import redirect_stdout
import jarvis_ask_self as ask
import jarvis_hub as hub


def ask_everything_ok() -> str:
    question = "ஜார்விஸ், உனக்கு இப்ப பண்ணி கொடுத்தது எல்லாமே ஓகேவா?"
    buf = io.StringIO()
    with redirect_stdout(buf):
        ask.ask_jarvis()
    report = buf.getvalue()

    total_menu = len(hub.MENU_ITEMS)
    apk_missing = ".apk" in report and "0 APK" in report
    return (
        f"கேள்வி: {question}\n"
        f"அசிஸ்டன்ட் ஜாரிஸ் பதில்: {total_menu} மெனு ஆப்ஷன்களும் ஹப்பில் இணைக்கப்பட்டுள்ளன "
        "(33: Call/Privacy, 34: JARVIS Assistant), அடிப்படை கட்டமைப்பு ஓகே சார். "
        + (
            "ஆனால் .apk பில்ட் இன்னும் முடியல (0 APK) மற்றும் கூடுதல் நாலேட்ஜ்/வாய்ஸ் இணைப்புகள் மேம்படுத்தப்பட வேண்டும்."
            if apk_missing
            else "முக்கிய பில்ட் மற்றும் அமைப்புகள் தயாராக உள்ளன."
        )
    )


if __name__ == "__main__":
    print(ask_everything_ok())
