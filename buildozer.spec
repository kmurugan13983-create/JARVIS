[app]
p4a.branch = develop
title = JARVIS
package.name = jarvis
package.domain = org.jarvis
source.dir = android_app
source.include_exts = py,png,jpg,kv,atlas,json,sh
version = 1.0.0
requirements = python3==3.11.0,kivy,plyer,hostpython3==3.11.0
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,ACCESS_NETWORK_STATE,RECORD_AUDIO,CAMERA,READ_MEDIA_IMAGES,READ_EXTERNAL_STORAGE
android.api = 33
android.minapi = 21
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
