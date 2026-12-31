[app]

title = Mic Bluetooth TV Android
package.name = mickaraoke
package.domain = org.mickaraoke

source.dir = .
source.include_exts = py,png,jpg,kv,atlas

version = 1.0

requirements = python3,kivy,pyjnius

orientation = landscape
fullscreen = 0

android.permissions = INTERNET, RECORD_AUDIO, BLUETOOTH, BLUETOOTH_ADMIN, BLUETOOTH_CONNECT, MODIFY_AUDIO_SETTINGS, FOREGROUND_SERVICE, FOREGROUND_SERVICE_MICROPHONE
android.api = 33
android.minapi = 21
android.accept_sdk_license = True
p4a.branch = develop

services = karaokeservice:service.py:foreground

[buildozer]

log_level = 2
warn_on_root = 1
