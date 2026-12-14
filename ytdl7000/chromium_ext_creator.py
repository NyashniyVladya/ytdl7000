# -*- coding: utf-8 -*-
"""
@author: Vladya
"""

import os
import platform
import json
import shutil
import base64
import hashlib
import pathlib
from . import __version__ as _version


NATIVE_APP_NAME = "vladya.ytdl7000.main"

EXT_KEY = (
    b"""MIIBIjANBgkqhkiG9w0BAQEFAAO"""
    b"""CAQ8AMIIBCgKCAQEAz8peGmUY84"""
    b"""Zl+M95Ibtp0yeAzR7BuR27/w8eP"""
    b"""ZfQSlLYqRdJh1Jh8IOHc+1LS8D/"""
    b"""oNZIzGR87JR10wFENrC7GY2XyqA"""
    b"""V2YyzsTgh86pKVq88enfxHjLfRx"""
    b"""DAZnAXelsOhJtovPCPNSFzGCrsj"""
    b"""7JkeZPgjU2uMphPp+fZ/9b2vppa"""
    b"""DmKZ7dcuLQIbXpOr+1u66qDvwCX"""
    b"""CSn/L1T/LPFegdia7KQ509eE9CH"""
    b"""pBBzO9eGNmlEizb7bOojnIMM8ke"""
    b"""+Xk/yZzTJDWVGQk8eHGO5GeE72h"""
    b"""I4choEB3Bob5h84X+jite+2FsZH"""
    b"""UsGUWXZxKNqwdAi10MpAH0hUddM"""
    b"""tMENS9YQIDAQAB"""
)

EXT_DIR = pathlib.Path.home().resolve(True)

NATIVE_HOSTS_DIR = "NativeMessagingHosts"
BROWSERS_PATH_PREFIXES = {
    "Linux": "~/.config",
    "Darwin": "~/Library/Application Support",
    "Windows": "Software"
}
BROWSERS_PATHES = {
    "Linux": {
        "chromium": "chromium",
        "google-chrome": "google-chrome",
        "google-chrome-beta": "google-chrome-beta",
        "google-chrome-unstable": "google-chrome-unstable",
        "brave": "~BraveSoftware/Brave-Browser",
        "brave-beta": "BraveSoftware/Brave-Browser-Beta",
        "brave-nightly": "BraveSoftware/Brave-Browser-Nightly",
        "microsoft-edge": "microsoft-edge",
        "microsoft-edge-beta": "microsoft-edge-beta",
        "microsoft-edge-dev": "microsoft-edge-dev",
        "vivaldi": "vivaldi",
        "vivaldi-snapshot": "vivaldi-snapshot",
        "opera": "opera",
        "opera-beta": "opera-beta",
        "opera-developer": "opera-developer",
        "yandex-browser": "yandex-browser",
        "thorium": "thorium",
        "ungoogled-chromium": "chromium"
    },
    "Darwin": {
        "chromium": "Chromium",
        "google-chrome": "Google/Chrome",
        "google-chrome-beta": "Google/Chrome Beta",
        "google-chrome-canary": "Google/Chrome Canary",
        "brave": "BraveSoftware/Brave-Browser",
        "microsoft-edge": "Microsoft Edge",
        "microsoft-edge-beta": "Microsoft Edge Beta",
        "microsoft-edge-dev": "Microsoft Edge Dev",
        "vivaldi": "Vivaldi",
        "opera": "com.operasoftware.Opera",
        "yandex-browser": "Yandex/YandexBrowser"
    },
    "Windows": {
        "chromium": "Chromium",
        "google-chrome": "Google\\Chrome",
        "google-chrome-beta": "Google\\Chrome",
        "google-chrome-canary": "Google\\Chrome",
        "brave": "BraveSoftware\\Brave-Browser",
        "microsoft-edge": "Microsoft\\Edge",
        "vivaldi": "Vivaldi",
        "opera": "Google\\Chrome",
        "yandex-browser": "Yandex\\YandexBrowser"
    }
}


def _get_ext_id(ext_key):
    _alph = "abcdefghijklmnop"
    result = ""
    for _byte in hashlib.sha256(base64.b64decode(ext_key)).digest()[:16]:
        result += _alph[(_byte >> 4)]
        result += _alph[(_byte & 0b1111)]
    return result


def create_manifest():

    exe_path = pathlib.Path(shutil.which("ytdl7000_native_host")).resolve(True)

    ext_manifest = {
        "manifest_version": 3,  # Constant value
        "name": "ytdl7000",
        "version": _version,
        "key": EXT_KEY.decode("utf_8"),
        "description": "Chromium ext for download videos from websites",
        "action": {
            "default_popup": "popup.html"
        },
        "permissions": [
            "activeTab",
            "cookies",
            "nativeMessaging"
        ],
        "icons": {
            "16": "icons/icon16.png",
            "48": "icons/icon48.png",
            "128": "icons/icon128.png",
            "256": "icons/icon256.png",
        },
        "host_permissions": [
            "http://*/*",
            "https://*/*"
        ]
    }

    native_messaging_manifest = {
        "name": NATIVE_APP_NAME,
        "description": "Video downloader from websites",
        "path": str(exe_path),
        "type": "stdio",
        "allowed_origins": [
            "chrome-extension://{0}/".format(_get_ext_id(EXT_KEY))
        ]
    }

    return (ext_manifest, native_messaging_manifest)


def main():


    # ext
    ext_folder = EXT_DIR.joinpath("ytdl7000_ext").resolve()
    if ext_folder.exists():
        shutil.rmtree(ext_folder)

    ext_folder.mkdir(parents=True)

    _files = pathlib.Path(__file__).parent.joinpath("_data").joinpath("_ext")
    _files = _files.resolve(True)
    for dp, _, fns in os.walk(_files):
        dp = pathlib.Path(dp).resolve(True)
        for fn in map(dp.joinpath, fns):
            target_fn = ext_folder.joinpath(fn.relative_to(_files))
            target_fn.parent.mkdir(parents=True, exist_ok=True)
            with target_fn.open("wb") as _file_write:
                with fn.open("rb") as _file_read:
                    _file_write.write(_file_read.read())

    manifest, native_manifest = create_manifest()

    with ext_folder.joinpath("manifest.json").open(
        'w',
        encoding="utf_8"
    ) as _file_write:
        json.dump(manifest, _file_write, ensure_ascii=False, indent=4)

    _platform = platform.system()
    if _platform not in BROWSERS_PATHES:
        # Undefined OS
        return

    match _platform:

        case "Windows":
            native_manifest_fn = ext_folder.joinpath(
                "{0}.json".format(NATIVE_APP_NAME)
            )
            with native_manifest_fn.open('w', encoding="utf_8") as _fw:
                json.dump(native_manifest, _fw, ensure_ascii=False, indent=4)
            set_native_win(native_manifest_fn)

        case "Linux" | "Darwin":
            for browser_path in BROWSERS_PATHES[_platform].values():
                browser_path = pathlib.Path(
                    BROWSERS_PATH_PREFIXES[_platform]
                ).joinpath(browser_path).expanduser()
                if not browser_path.is_dir():
                    continue
                native_manifest_fn = browser_path.joinpath(
                    NATIVE_HOSTS_DIR,
                    "{0}.json".format(NATIVE_APP_NAME)
                )
                native_manifest_fn.parent.mkdir(parents=True, exist_ok=True)
                with native_manifest_fn.open('w', encoding="utf_8") as _fw:
                    json.dump(native_manifest, _fw, ensure_ascii=False, indent=4)

        case _:
            # Undefined OS
            return


def set_native_win(manifest):

    import winreg

    manifest = str(pathlib.Path(manifest).absolute())

    def _cr_key(key, sub_key):
        return winreg.CreateKeyEx(key, sub_key, access=winreg.KEY_WRITE)

    def _set_val(key, name, value):
        return winreg.SetValueEx(key, name, 0, winreg.REG_SZ, value)

    for browser_regpath in BROWSERS_PATHES["Windows"].values():
        browser_regpath = pathlib.PureWindowsPath(
            BROWSERS_PATH_PREFIXES["Windows"]
        ).joinpath(browser_regpath)
        regpath = browser_regpath.joinpath(NATIVE_HOSTS_DIR)
        for hkey in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):

            try:
                with winreg.OpenKey(hkey, str(browser_regpath)):
                    pass
            except Exception:
                continue

            try:
                with _cr_key(hkey, str(regpath)) as _key:
                    with _cr_key(_key, NATIVE_APP_NAME) as _key2:
                        _set_val(_key2, "", manifest)
            except Exception:
                pass
