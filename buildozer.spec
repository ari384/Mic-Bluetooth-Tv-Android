[app]

title = Mic Bluetooth TV Android
package.name = mickaraoke
package.domain = org.mickaraoke

source.dir = .
source.include_exts = py,png,jpg,kv,atlas
source.exclude_dirs = tests, bin, venv, .git, .github, .buildozer

version = 1.0

requirements = python3,kivy,pyjnius

orientation = landscape
fullscreen = 0

android.permissions = INTERNET, RECORD_AUDIO, BLUETOOTH, BLUETOOTH_ADMIN, BLUETOOTH_CONNECT, MODIFY_AUDIO_SETTINGS, FOREGROUND_SERVICE, WAKE_LOCK, FOREGROUND_SERVICE_MICROPHONE
android.api = 34
android.minapi = 21
android.accept_sdk_license = True
p4a.branch = release-2024.01.21

services = karaokeservice:service.py
android.manifest.intent_filters = intent_filters.xml

[buildozer]

log_level = 2
warn_on_root = 1
