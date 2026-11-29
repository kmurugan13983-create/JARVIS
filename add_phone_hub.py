from pathlib import Path

p = Path("jarvis.py")
s = p.read_text()

menu = "15. VOICE SYSTEM CONTROL\n"
branch = '''        elif choice == "16":
            from modules.phone_tracker import phone_tracker_menu
            phone_tracker_menu()

'''

if "16. PHONE TRACKER HUB" not in s:
    assert menu in s, "Menu location missing"
    s = s.replace(menu, menu + "16. PHONE TRACKER HUB\n", 1)

if 'elif choice == "16":' not in s:
    marker = '        elif choice == "11":'
    assert marker in s, "Exit location missing"
    s = s.replace(marker, branch + marker, 1)

p.write_text(s)
print("PHONE HUB MENU PATCH: PASS")
