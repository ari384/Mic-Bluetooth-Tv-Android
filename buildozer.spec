[app]
title = mic bluetooth tv android
package.name = mic-karoke
package.domain = org.mic-karoke
version = 1.0

requirements = python3,kivy,pyjnius
android.permissions = RECORD_AUDIO, BLUETOOTH, BLUETOOTH_ADMIN, BLUETOOTH_CONNECT, MODIFY_AUDIO_SETTINGS, FOREGROUND_SERVICE, FOREGROUND_SERVICE_MICROPHONE
services = karaokeservice:service.py:foreground
