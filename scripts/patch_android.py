#!/usr/bin/env python3
"""Run AFTER `npx cap add android` and BEFORE the Gradle build.
Customises the freshly generated Capacitor Android project for TMChat:
  * permissions (camera / microphone / notifications / audio routing for calls)
  * MainActivity with edge-to-edge (needed by the SystemBars plugin)
  * brand launcher icons + branded native splash images (replaces the default Capacitor logo)
  * versionCode / versionName
Every step is defensive: a missing pattern prints a WARNING and the build goes on."""
import os, re, sys, glob, shutil, json

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
AND = os.path.join(ROOT, 'android')
RES = os.path.join(AND, 'app', 'src', 'main', 'res')
cfg = json.load(open(os.path.join(ROOT, 'capacitor.config.json')))
APPID = cfg['appId']
VCODE = os.environ.get('VERSION_CODE', '1'); VNAME = os.environ.get('VERSION_NAME', '1.0.0')
warn = lambda m: print('WARNING:', m)

def rw(path, fn):
    s = open(path, encoding='utf-8').read(); n = fn(s)
    if n != s: open(path, 'w', encoding='utf-8').write(n)
    return n != s

# ---- 1. manifest -----------------------------------------------------------
man = os.path.join(AND, 'app', 'src', 'main', 'AndroidManifest.xml')
PERMS = ['ACCESS_NETWORK_STATE', 'CAMERA', 'RECORD_AUDIO', 'MODIFY_AUDIO_SETTINGS', 'POST_NOTIFICATIONS', 'VIBRATE', 'WAKE_LOCK']
def patch_manifest(s):
    add = ''
    for p in PERMS:
        if 'android.permission.%s"' % p not in s: add += '    <uses-permission android:name="android.permission.%s" />\n' % p
    for f in ('camera', 'microphone', 'camera.autofocus'):
        if 'android.hardware.%s"' % f not in s: add += '    <uses-feature android:name="android.hardware.%s" android:required="false" />\n' % f
    if add and '</manifest>' in s: s = s.replace('</manifest>', add + '</manifest>', 1)
    elif add: warn('no </manifest> found')
    m = re.search(r'android:configChanges="([^"]*)"', s)
    if m and 'density' not in m.group(1): s = s.replace(m.group(0), 'android:configChanges="%s|density"' % m.group(1), 1)
    if 'android:windowSoftInputMode' not in s: s = s.replace('<activity', '<activity\n            android:windowSoftInputMode="adjustResize"', 1)
    return s
if os.path.exists(man): rw(man, patch_manifest)
else: warn('AndroidManifest.xml not found')

# ---- 2. MainActivity (edge-to-edge) ----------------------------------------
pkgdir = os.path.join(AND, 'app', 'src', 'main', 'java', *APPID.split('.'))
act = os.path.join(pkgdir, 'MainActivity.java')
found = glob.glob(os.path.join(AND, 'app', 'src', 'main', 'java', '**', 'MainActivity.java'), recursive=True)
if found: act = found[0]
os.makedirs(os.path.dirname(act), exist_ok=True)
pkg = re.search(r'^package\s+([\w.]+);', open(act, encoding='utf-8').read(), re.M).group(1) if os.path.exists(act) else APPID
open(act, 'w', encoding='utf-8').write('''package %s;

import android.os.Bundle;
import androidx.activity.EdgeToEdge;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        EdgeToEdge.enable(this);
        super.onCreate(savedInstanceState);
    }
}
''' % pkg)

# ---- 3. icons ---------------------------------------------------------------
ov = os.path.join(ROOT, 'res-overlay')
if os.path.isdir(ov):
    for src in glob.glob(os.path.join(ov, '**', '*.png'), recursive=True):
        dst = os.path.join(RES, os.path.relpath(src, ov)); os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst)
    adaptive = '<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n    <background android:drawable="@mipmap/ic_launcher_bg"/>\n    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n</adaptive-icon>\n'
    d = os.path.join(RES, 'mipmap-anydpi-v26'); os.makedirs(d, exist_ok=True)
    for n in ('ic_launcher.xml', 'ic_launcher_round.xml'): open(os.path.join(d, n), 'w').write(adaptive)
    # the template ships webp/png copies of the foreground; ours replace them by name, remove same-name duplicates in other formats
    for n in ('ic_launcher', 'ic_launcher_round', 'ic_launcher_foreground'):
        for f in glob.glob(os.path.join(RES, 'mipmap-*', n + '.webp')): os.remove(f)
else: warn('res-overlay missing')

# ---- 4. native splash (the generic Capacitor logo must not stay) -----------
try:
    from PIL import Image
    logo = Image.open(os.path.join(ROOT, 'assets', 'logo.png')).convert('RGBA')
    def splash(w, h):
        im = Image.new('RGB', (w, h)); px = im.load(); top, bot = (33, 68, 138), (6, 12, 31)
        for y in range(h):
            t = y / max(1, h - 1); c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
            for x in range(w): px[x, y] = c
        k = int(min(w, h) * .30); lg = logo.resize((k, k), Image.LANCZOS); im = im.convert('RGBA'); im.alpha_composite(lg, ((w - k) // 2, (h - k) // 2)); return im.convert('RGB')
    n = 0
    for f in glob.glob(os.path.join(RES, 'drawable*', 'splash*.png')):
        w, h = Image.open(f).size; splash(w, h).save(f); n += 1
    print('splash images replaced:', n)
except Exception as e: warn('splash not replaced: %r' % e)

# ---- 5. version ---------------------------------------------------------------
bg = os.path.join(AND, 'app', 'build.gradle')
if os.path.exists(bg):
    def pv(s):
        s, a = re.subn(r'versionCode\s*=?\s*\d+', 'versionCode = %s' % VCODE, s, count=1)
        s, b = re.subn(r'versionName\s*=?\s*"[^"]*"', 'versionName = "%s"' % VNAME, s, count=1)
        if not (a and b): warn('versionCode/versionName pattern not found in build.gradle')
        return s
    rw(bg, pv)
else: warn('app/build.gradle not found')
print('patch done: appId=%s versionCode=%s versionName=%s' % (APPID, VCODE, VNAME))
