[app]

# Uygulama bilgileri
title = Gam Eğitim
package.name = gam-egitim
package.domain = com.gam
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf,json
version = 1.0.0

# Gereksinimler
requirements = python3,kivy,pillow

# Android ayarları
android.permissions = INTERNET
android.api = 33
android.minapi = 24
android.ndk = 25b
android.sdk = 33
android.accept_sdk_license = True
android.arch = arm64-v8a
android.archarmeabi-v7a = True

# Pencere ayarları
fullscreen = 0
orientation = landscape
window_icon = 
presplash = 

# Build ayarları
log_level = 2
warn_on_root = 1

# Icon ve presplash
# icon.filename = %(source.dir)s/assets/icon.png
# presplash.filename = %(source.dir)s/assets/presplash.png

#(strip = True
#png-optimized = True
