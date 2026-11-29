import urllib.parse
import urllib.request
import html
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




def google_person_search(speak=None):
    query = input("Enter person's name or phone number: ").strip()
    if not query:
        print("Please enter a name or phone number.")
        return

    search_url = (
        "https://html.duckduckgo.com/html/?q="
        + urllib.parse.quote_plus(query)
    )

    print()
    print("JARVIS: Searching public web in background...")

    try:
        request = urllib.request.Request(
            search_url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(request, timeout=20) as response:
            page = response.read().decode("utf-8", errors="ignore")

        anchors = re.findall(
            r'<a[^>]*class="result__a"[^>]*href="([^"]*)"[^>]*>(.*?)</a>',
            page,
            flags=re.I | re.S
        )

        snippets = re.findall(
            r'<(?:a|div)[^>]*class="result__snippet"[^>]*>(.*?)</(?:a|div)>',
            page,
            flags=re.I | re.S
        )

        results = []

        for index, (url, title) in enumerate(anchors[:5], 1):
            title = html.unescape(
                re.sub(r"<.*?>", "", title)
            ).strip()

            url = html.unescape(url).replace("&amp;", "&")
            snippet = ""

            if index - 1 < len(snippets):
                snippet = html.unescape(
                    re.sub(r"<.*?>", "", snippets[index - 1])
                ).strip()

            results.append(
                str(index) + ". " + title
                + chr(10) + "URL: " + url
                + chr(10) + snippet
            )

        if results:
            message = "JARVIS BACKGROUND SEARCH RESULTS" + chr(10) + chr(10)
            message += (chr(10) + chr(10)).join(results)
        else:
            message = "No public search results found."

        print()
        print(message)

        if speak:
            speak(message[:3500])

    except Exception as e:
        message = "Background search error: " + str(e)
        print(message)
        if speak:
            speak(message)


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



def phone_tracker_menu(speak=None):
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
            google_person_search(speak)
        elif choice == "7":
            break
        else:
            print("Invalid choice.")
