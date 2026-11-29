import subprocess
import re
from urllib.parse import urlparse

def phone_lookup():
    number = input("Enter phone number with country code (+91): ").strip()

    if not re.fullmatch(r"\+?[0-9][0-9\s-]{6,18}", number):
        print("Invalid phone number.")
        return

    try:
        import phonenumbers
        from phonenumbers import geocoder, carrier

        parsed = phonenumbers.parse(number, "IN" if not number.startswith("+") else None)

        print("\n--- PHONE INFORMATION ---")
        print("Valid:", phonenumbers.is_valid_number(parsed))
        print("Possible:", phonenumbers.is_possible_number(parsed))
        print("Country:", phonenumbers.region_code_for_number(parsed))
        print("Region:", geocoder.description_for_number(parsed, "en"))
        print("Carrier:", carrier.name_for_number(parsed, "en"))
        print("Number Type:", phonenumbers.number_type(parsed))

        print("\nNote: Region and carrier data are not live SIM tracking.")
    except ImportError:
        print("Install required package:")
        print("pip install phonenumbers")
    except Exception as e:
        print("Lookup error:", e)



def google_person_search():
    from urllib.parse import quote_plus

    query = input("Enter person's name or phone number: ").strip()
    if not query:
        print("Please enter a name or phone number.")
        return

    search_url = "https://www.google.com/search?q=" + quote_plus(query)
    print("\\nOpening Google public search...")
    try:
        subprocess.run(["termux-open-url", search_url], check=True)
        print("Google search opened.")
    except Exception as e:
        print("Could not open Google Search:", e)


def friend_location():
    print("\nAsk your friend to share their live location.")
    print("Paste their Google Maps sharing link below.")
    link = input("Location link: ").strip()

    try:
        parsed = urlparse(link)
        allowed = (
            parsed.scheme == "https"
            and parsed.hostname in (
                "maps.app.goo.gl",
                "www.google.com",
                "google.com",
                "maps.google.com",
            )
        )

        if not allowed:
            print("Invalid or unsupported Maps link.")
            return

        subprocess.run(["termux-open-url", link], check=True)
        print("Friend's shared location opened.")
    except Exception as e:
        print("Could not open location:", e)


def own_location():
    print("\nGetting this phone's location...")
    try:
        result = subprocess.run(
            ["termux-location"],
            capture_output=True,
            text=True,
            timeout=30
        )
        if result.returncode == 0:
            print(result.stdout)
        else:
            print("Location unavailable. Check Termux:API permissions.")
            print(result.stderr)
    except Exception as e:
        print("Location error:", e)


def open_location_map():
    import subprocess
    print("\\nOpening Google Maps...")
    try:
        subprocess.run(
            ["termux-open-url", "https://www.google.com/maps"],
            check=True
        )
    except Exception as e:
        print("Could not open Google Maps:", e)



def phone_tracker_menu():
    while True:
        print("""
╔════════════════════════════════╗
       JARVIS PHONE TRACKER
╚════════════════════════════════╝

1. Phone Country / Region
2. SIM Carrier Information
3. Friend Shared Location
4. Open Location Map
5. This Phone's Location
6. Google Person / Number Search
7. Back
""")
        choice = input("Select: ").strip()

        if choice in ("1", "2"):
            phone_lookup()
        elif choice == "3":
            friend_location()
        elif choice == "4":
            open_location_map()
        elif choice == "5":
            own_location()
        elif choice == "6":
            google_person_search()
        elif choice == "7":
            break
        else:
            print("Invalid choice.")
