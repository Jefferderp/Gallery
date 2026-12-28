"""Exercise the signed APK on the disposable CI emulator with real MediaStore changes."""
import os
import re
import subprocess
import time
import xml.etree.ElementTree as ET

PKG = 'org.fossify.gallery'


def adb(*args):
    return subprocess.check_output(['adb', '-e', *map(str, args)], timeout=180 if args[0] == 'install' else 40, text=True).strip()


def shell(*args):
    return adb('shell', *args)


def launch():
    print(shell('am', 'start', '-W', '-a', 'android.intent.action.MAIN', '-c',
                'android.intent.category.LAUNCHER', '-f', '0x10200000', '-n',
                PKG + '/.activities.SplashActivity.Green'))


def add(folder, name):
    path = f'/sdcard/Pictures/{folder}/{name}.png'
    shell('mkdir', '-p', f'/sdcard/Pictures/{folder}')
    shell('screencap', '-p', path)
    shell('am', 'broadcast', '-a', 'android.intent.action.MEDIA_SCANNER_SCAN_FILE', '-d', 'file://' + path)
    for _ in range(15):
        if name + '.png' in shell('content', 'query', '--uri', 'content://media/external/images/media', '--projection', '_display_name'):
            return
        time.sleep(1)
    raise AssertionError('MediaStore did not index ' + path)


def check(label, grid, folder=None, photos=None):
    log, nodes = [], []
    deadline = time.monotonic() + 40
    while time.monotonic() < deadline:
        log = adb('logcat', '-d', '-v', 'raw', '-s', 'GalleryRefresh:D').splitlines()
        shell('uiautomator', 'dump', '/sdcard/ui.xml')
        nodes = list(ET.fromstring(shell('cat', '/sdcard/ui.xml')).iter('node'))
        folders = [n for n in nodes if folder and folder in n.get('text', '')]
        count = sum(n.get('resource-id', '').endswith('/media_item_holder') for n in nodes)
        if grid in log and (not folder or folders) and (photos is None or count == photos):
            assert log.count(grid) == 1, log
            print('PASS:', label, grid, folder, count, 'thumbnails')
            return folders[0] if folders else None
        time.sleep(1)
    print(log, [(n.get('resource-id'), n.get('text')) for n in nodes][:70])
    raise AssertionError(label)


def home():
    shell('input', 'keyevent', 'HOME')
    time.sleep(2)
    adb('logcat', '-c')


def recents():
    shell('input', 'keyevent', 'APP_SWITCH')
    time.sleep(2)
    shell('input', 'tap', width // 2, height // 2)


def main():
    assert shell('getprop', 'ro.kernel.qemu') == '1'
    print(adb('install', '--no-streaming', '-g', os.environ['APK']))
    shell('setprop', 'log.tag.GalleryRefresh', 'DEBUG')
    shell('input', 'keyevent', 'KEYCODE_WAKEUP')
    shell('wm', 'dismiss-keyguard')
    add('ColdAlbum', 'cold')
    adb('logcat', '-c')
    launch()
    check('cold launch', 'directories', 'ColdAlbum')
    pid = shell('pidof', PKG)
    home()
    add('WarmAlbum', 'warm')
    launch()
    node = check('warm launcher', 'directories', 'WarmAlbum')
    assert pid == shell('pidof', PKG)
    assert node is not None
    x1, y1, x2, y2 = map(int, re.findall(r'\d+', node.attrib['bounds']))
    shell('input', 'tap', (x1 + x2) // 2, (y1 + y2) // 2)
    time.sleep(2)
    assert 'MediaActivity' in shell('dumpsys', 'activity', 'top')
    home()
    add('WarmAlbum', 'recent')
    recents()
    check('warm Recents', 'media', photos=2)
    assert pid == shell('pidof', PKG)
    home()
    add('WarmAlbum', 'launcher')
    launch()
    check('warm launcher inside album', 'media', photos=3)
    assert pid == shell('pidof', PKG)
    adb('logcat', '-c')
    shell('input', 'swipe', width // 2, height // 3, width // 2, height * 4 // 5, 650)
    check('manual pull', 'media', photos=3)


if __name__ == '__main__':
    width, height = map(int, re.findall(r'\d+', shell('wm', 'size'))[-2:])
    try:
        main()
    except Exception:
        print(adb('logcat', '-b', 'crash', '-d')[-3000:])
        print(shell('dumpsys', 'activity', 'activities')[:1600])
        raise
