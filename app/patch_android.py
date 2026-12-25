# cap add android sonrasi: yalniz dikey, mikrofon izni, sabit test imzasi
import os, re
m = 'android/app/src/main/AndroidManifest.xml'
s = open(m).read()
s = s.replace('<activity', '<activity\n            android:screenOrientation="portrait"', 1)
s = s.replace('</manifest>',
    '    <uses-permission android:name="android.permission.RECORD_AUDIO" />\n'
    '    <uses-permission android:name="android.permission.MODIFY_AUDIO_SETTINGS" />\n'
    '    <uses-feature android:name="android.hardware.microphone" android:required="false" />\n'
    '</manifest>')
open(m, 'w').write(s)
g = 'android/app/build.gradle'
s = open(g).read()
s, n = re.subn(r'versionCode \d+', 'versionCode ' + os.environ.get('GITHUB_RUN_NUMBER', '1'), s)
assert n == 1
s += '''
// yalnizca test surumu icin; magaza surumu ayri ve gizli bir anahtarla imzalanacak
android { signingConfigs { debug {
    storeFile file("../../test.keystore")
    storePassword "android"
    keyAlias "androiddebugkey"
    keyPassword "android"
} } }
'''
open(g, 'w').write(s)
