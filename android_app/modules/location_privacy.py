import re
import subprocess

COUNTRY_CODES = {
    "1": "USA / Canada",
    "7": "Russia / Kazakhstan",
    "20": "Egypt",
    "27": "South Africa",
    "33": "France",
    "34": "Spain",
    "39": "Italy",
    "44": "United Kingdom",
    "49": "Germany",
    "52": "Mexico",
    "55": "Brazil",
    "61": "Australia",
    "62": "Indonesia",
    "63": "Philippines",
    "64": "New Zealand",
    "65": "Singapore",
    "81": "Japan",
    "82": "South Korea",
    "86": "China",
    "91": "India",
    "92": "Pakistan",
    "94": "Sri Lanka",
    "971": "United Arab Emirates",
    "966": "Saudi Arabia",
    "880": "Bangladesh",
}

def privacy_check():
    print("\n🔒 JARVIS LOCATION PRIVACY CHECK")
    try:
        result = subprocess.run(
            ["settings", "get", "secure", "location_mode"],
            capture_output=True, text=True, timeout=5
        )
        mode = result.stdout.strip()

        if mode == "0":
            print("✅ Device Location: OFF")
        elif mode in ("1", "2", "3"):
            print("⚠️ Device Location: ON")
        else:
            print("⚠️ Location status could not be confirmed:", mode or "Unknown")

    except Exception as e:
        print("Location setting check unavailable:", e)

    try:
        result = subprocess.run(
            ["cmd", "appops", "get", "com.termux", "COARSE_LOCATION"],
            capture_output=True, text=True, timeout=5
        )
        print("Termux location permission:", result.stdout.strip() or "Not reported")
    except Exception:
        print("Termux permission details unavailable.")

    print("\nகுறிப்பு: இது அடிப்படைச் சரிபார்ப்பு மட்டுமே.")
    print("மற்ற Apps அல்லது Google Account Location Sharing-ஐ")
    print("இது முழுமையாகச் சரிபார்க்காது.")

def open_shared_location():
    print("\n📍 FRIEND'S SHARED GOOGLE MAPS LOCATION")
    print("நண்பர் சம்மதத்துடன் அனுப்பிய Maps link-ஐ மட்டும் உள்ளிடுங்கள்.")
    link = input("Google Maps Link: ").strip()

    allowed = (
        "https://maps.app.goo.gl/",
        "https://www.google.com/maps",
        "https://maps.google.com/",
    )

    if not link.startswith(allowed):
        print("❌ சரியான Google Maps link இல்லை.")
        return

    try:
        subprocess.run(["termux-open", link], check=True, timeout=10)
        print("✅ Shared location link opened.")
    except Exception as e:
        print("Link open செய்ய முடியவில்லை:", e)

def number_country():
    print("\n📱 PHONE NUMBER COUNTRY CHECK")
    number = input("International number (+91...): ").strip()
    number = re.sub(r"[\s()-]", "", number)

    if not re.fullmatch(r"\+[0-9]{7,15}", number):
        print("❌ +CountryCode உடன் சரியான எண்ணை உள்ளிடுங்கள்.")
        return

    digits = number[1:]
    for length in (3, 2, 1):
        code = digits[:length]
        if code in COUNTRY_CODES:
            print("Country code:", "+" + code)
            print("Country:", COUNTRY_CODES[code])
            print("✅ Country code identified.")
            print("குறிப்பு: இது எண்ணின் நாட்டுக் குறியீடு மட்டுமே.")
            print("உரிமையாளர், Carrier அல்லது Live Location கிடையாது.")
            return

    print("இந்த நாட்டுக் குறியீடு பட்டியலில் இல்லை.")

def main():
    while True:
        print("""
╔══════════════════════════════════╗
     JARVIS LOCATION PRIVACY
╚══════════════════════════════════╝
1. Privacy Check
2. Open Friend's Shared Maps Location
3. Phone Number Country Check
4. Exit
""")
        choice = input("Select: ").strip()

        if choice == "1":
            privacy_check()
        elif choice == "2":
            open_shared_location()
        elif choice == "3":
            number_country()
        elif choice == "4":
            print("JARVIS Privacy Module Closed.")
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
