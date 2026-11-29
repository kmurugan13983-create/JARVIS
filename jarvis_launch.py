from pathlib import Path
import os

P = Path.home() / "storage/shared/Documents/JARVIS_AI_GAME"

print("JARVIS GAME PROJECT")
print("===================")

for name in ["project.godot", "main.tscn", "main.gd", "player.gd"]:
    f = P / name
    print(("PASS" if f.exists() else "MISSING"), name)

print("\nPROJECT LOCATION:")
print(P)

print("\nOpening project folder...")
os.system('am start -a android.intent.action.VIEW -d "content://com.android.externalstorage.documents/document/primary%3ADocuments%2FJARVIS_AI_GAME"')
