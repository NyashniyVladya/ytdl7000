# -*- coding: utf-8 -*-
"""
@author: Vladya
"""

import re
import sys
import time
import logging
import os
import io
import platform
import subprocess
import json
import argparse
import struct
import pathlib
import shutil
import yt_dlp
import audiobook_split_ffmpeg
from . import utils

__author__ = "Vladya"
__version__ = "1.22.1"


def _get_logger():
    result = logging.getLogger(__name__)
    _formatter = logging.Formatter("[%(name)s] [%(levelname)s] %(message)s")
    _handler = logging.StreamHandler()
    _handler.setFormatter(_formatter)

    result.addHandler(_handler)
    result.setLevel(logging.DEBUG)
    return result


LOGGER = _get_logger()
del _get_logger


TERMINALS = {
    "Linux": {
        "gnome-terminal": ("--", ),
        "kgx": ("-e", ),
        "ptyxis": ("--", ),
        "konsole": ("-e", ),
        "xfce4-terminal": ("-x", ),
        "qterminal": ("-e", ),
        "mate-terminal": ("-x", ),
        "lxterminal": ("-e", ),
        "deepin-terminal": ("-e", ),
        "cosmic-term": (),
        "tilix": ("-e", ),
        "terminator": ("-x", ),
        "alacritty": ("-e", ),
        "kitty": (),
        "wezterm": ("start", "--", ),
        "foot": (),
        "xterm": ("-e", ),
        "urxvt": ("-e", ),
        "st": ("-e", ),
        "rxvt": ("-e", ),
        "Eterm": ("-e", ),
        "terminology": ("-e", ),
        "sakura": ("-x", ),
        "guake": ("-e", ),
        "tilda": ("-c", )
    },
    "Windows": {
        "cmd.exe": ("/k", ),
        "powershell.exe": ("-NoExit", "-Command", ),
        "pwsh.exe": ("-NoExit", "-Command", ),
        "wt.exe": (),
        "conhost.exe": ()
    },
    "Darwin": {
        "Terminal": (),
        "iTerm": (),
        "Alacritty": ("-e", ),
        "kitty": (),
        "wezterm": ("start", "--", )
    }
}


def _get_pp_options(use_sponsorblock, audio_only=False):

    params = (
        "--sponsorblock-mark", "all",
        "--concat-playlist", "multi_video"
    )

    if audio_only:
        params += (
            "-x", "--audio-format", "mp3"
        )
    else:
        params += (
            "--merge-output-format", "mp4",
            "--remux-video", "mp4"
        )

    if use_sponsorblock:
        params += (
            "--sponsorblock-remove", "all,-filler,-music_offtopic"
        )

    _, opts, _ = yt_dlp.parseOpts(params)
    yt_dlp.set_compat_opts(opts)
    yt_dlp.validate_options(opts)
    return tuple(yt_dlp.get_postprocessors(opts))


def download(
        *urls,
        savedir=None,
        best_height=1080,
        skip_errors=False,
        load_full_playlist=True,
        use_playlist_extra_folder=True,
        use_playlist_numeration=True,
        playlist_items=None,
        invert_playlist_numeration=False,
        audio_only=False,
        use_sponsorblock=True,
        cookies_txt=None,
        proxy=None
):

    best_height = int(best_height)
    assert (best_height >= 144)

    if savedir is None:
        _desktop = pathlib.Path.home().joinpath("Desktop").resolve(True)
        savedir = _desktop.joinpath("Videos").resolve()

    assert savedir, "No `savedir` was found"

    savedir = pathlib.Path(savedir).resolve()
    assert (not savedir.is_file()), "`savedir` must be directory"
    savedir.mkdir(parents=True, exist_ok=True)

    tempdir = savedir.joinpath("_temp{0}".format(int((time.time() * 1e5))))
    assert (not tempdir.is_file()), "`tempdir` must be directory"
    shutil.rmtree(tempdir, ignore_errors=True)
    tempdir.mkdir(parents=True, exist_ok=True)

    if audio_only:
        _format_param = "ba[acodec^=mp3]/ba/b/b*"
    else:
        _format_param = (
            "bv[height<={0}]+ba/"
            "b[height<={0}]/"
            "bv+ba/"
            "b/"
            "b*"
        ).strip().format(best_height)

    dest_filenames = set()

    info = None
    _pattern = re.compile("^(?P<num>\\d+)(?=\\.\\s)")

    def _f(_fn):

        _fn = pathlib.Path(_fn).resolve()

        def _sub_f(fn):

            if not load_full_playlist:
                return

            if not use_playlist_numeration:
                return

            if not invert_playlist_numeration:
                return

            assert info
            if "playlist_count" not in info:
                return

            _playlist_count = info["playlist_count"]
            size = str(len(str(_playlist_count)))

            _mtch = _pattern.search(fn.name)
            if not _mtch:
                return

            current_id = int(_mtch.group("num")) - 1
            new_id = (_playlist_count - current_id)
            new_id = "{0:>0{1}}".format(new_id, size)

            new_fn = fn.parent.joinpath(
                _pattern.sub(new_id, fn.name)
            )
            new_fn.parent.mkdir(parents=True, exist_ok=True)
            fn.replace(new_fn)

            return new_fn

        _new_fn = _sub_f(_fn)
        if _new_fn:
            dest_filenames.add(_new_fn)
        else:
            dest_filenames.add(_fn)

    params = {
        "min_views": None,
        "max_views": None,
        "age_limit": 21,
        "windowsfilenames": True,
        "paths": {
            "home": str(savedir),
            "temp": str(tempdir)
        },
        "format": _format_param,
        "final_ext": ("mp3" if audio_only else "mp4"),
        "overwrites": False,
        "postprocessors": _get_pp_options(
            use_sponsorblock=use_sponsorblock,
            audio_only=audio_only
        ),
        "js_runtimes": {
            "node": {},
            "deno": {}
        },
        "postprocessor_args": {
            "merger+ffmpeg_i1": ["-stream_loop", "-1"],
            "merger+ffmpeg_o1": ["-shortest", "-shortest_buf_duration", "0"]
        },
        "post_hooks": (_f, )
    }
    if not audio_only:
        params["merge_output_format"] = "mp4"

    if isinstance(playlist_items, str):
        playlist_items = playlist_items.strip()

    if playlist_items:
        params["playlist_items"] = playlist_items

    if skip_errors:
        params["ignoreerrors"] = True

    if proxy:
        params["proxy"] = proxy

    if load_full_playlist:
        if use_playlist_extra_folder or use_playlist_numeration:
            pattern = ""
            if use_playlist_extra_folder:
                pattern += "%(playlist)s/"
            if use_playlist_numeration:
                pattern += "%(playlist_index)s. "
            pattern += "%(title)s.%(ext)s"
            params["outtmpl"] = {"default": pattern}
    else:
        params["noplaylist"] = True

    if cookies_txt:
        params["cookiefile"] = io.StringIO(cookies_txt)

    try:

        for url in urls:

            with yt_dlp.YoutubeDL(params=params) as _downloader:
                info = _downloader.extract_info(
                    url,
                    download=False,
                    process=False
                )
                _downloader.download((url, ))

        return frozenset(dest_filenames)

    finally:
        shutil.rmtree(tempdir, ignore_errors=True)


def main_native_host():

    raw_len = sys.stdin.buffer.read(4)
    if not raw_len:
        return


    def send_answer(data):
        answer_raw = json.dumps(data).encode("utf_8")
        sys.stdout.buffer.write(struct.pack("<I", len(answer_raw)))
        sys.stdout.buffer.write(answer_raw)
        sys.stdout.buffer.flush()


    message_len, *_ = struct.unpack("<I", raw_len)
    message_raw = sys.stdin.buffer.read(message_len)
    message = json.loads(message_raw)

    try:

        _platform = platform.system()
        terminals = TERMINALS.get(_platform, None)
        if not terminals:
            answer = {
                "status": "error",
                "msg": "Undefined OS"
            }
            send_answer(answer)
            return

        command = []
        for terminal, terminal_args in terminals.items():
            terminal = shutil.which(terminal)
            if not terminal:
                continue
            command.append(terminal)
            command.extend(terminal_args)
            break
        else:
            answer = {
                "status": "error",
                "msg": "No terminal was found"
            }
            send_answer(answer)
            return

        command.append("ytdl7000")
        command.append(message.pop("url"))
        for k, v in message.items():
            command.append("--{0}".format(k))
            if v is True:
                continue
            command.append(str(v))

        kw = {}

        env = os.environ.copy()
        _path = env["PATH"].split(os.pathsep)

        if _platform == "Windows":
            kw["creationflags"] = subprocess.DETACHED_PROCESS
        else:
            kw["start_new_session"] = True
            with subprocess.Popen(
                ("bash", "-ilc", "printf \"%s\\n\" \"$PATH\""),
                stderr=subprocess.PIPE,
                stdout=subprocess.PIPE
            ) as pr:
                retcode = pr.wait()
                if retcode == 0:
                    sout, _ = pr.communicate()
                    sout = sout.decode("utf_8").strip()
                    _path.extend(sout.split(os.pathsep))

        env["PATH"] = os.pathsep.join(frozenset(_path))
        kw["env"] = env

        subprocess.Popen(command, **kw)

        answer = {
            "status": "ok",
            "msg": "Task was started",
            "command": command,
            "path": env["PATH"]
        }
        send_answer(answer)
        return

    except Exception as ex:
        answer = {
            "status": "exception",
            "type": str(type(ex)),
            "exc": str(ex),
            "args": list(map(str, ex.args))
        }
        send_answer(answer)
        return


def main():

    try:

        LOGGER.info("Start")

        parser = argparse.ArgumentParser("ytdl7000")
        parser.add_argument("urls", nargs='+')

        parser.add_argument("--savedir", default=None)
        parser.add_argument("--best-height", default=1080, type=int)
        parser.add_argument("--restart-attempts", default=5, type=int)
        parser.add_argument("--load-full-playlist", action="store_true")
        parser.add_argument("--use-playlist-extra-folder", action="store_true")
        parser.add_argument("--use-playlist-numeration", action="store_true")
        parser.add_argument("--invert-playlist-numeration", action="store_true")
        parser.add_argument("--playlist-items", default=None)
        parser.add_argument("--skip-errors", action="store_true")
        parser.add_argument("--audio-only", action="store_true")
        parser.add_argument("--use-sponsorblock", action="store_true")
        parser.add_argument("--cookies-txt", default=None)
        parser.add_argument("--proxy", default=None)
        parser.add_argument("--split-to-chapters", action="store_true")

        LOGGER.info("Parse args")
        namespace = parser.parse_args()

        params = dict(
            savedir=namespace.savedir,
            best_height=namespace.best_height,
            skip_errors=namespace.skip_errors,
            load_full_playlist=namespace.load_full_playlist,
            use_playlist_extra_folder=namespace.use_playlist_extra_folder,
            use_playlist_numeration=namespace.use_playlist_numeration,
            invert_playlist_numeration=namespace.invert_playlist_numeration,
            playlist_items=namespace.playlist_items,
            audio_only=namespace.audio_only,
            use_sponsorblock=namespace.use_sponsorblock,
            restart_attempts=namespace.restart_attempts,
            cookies_txt=namespace.cookies_txt,
            proxy=namespace.proxy,
            split_to_chapters=namespace.split_to_chapters
        )

        restart_attempts = params.pop("restart_attempts")
        split_to_chapters = params.pop("split_to_chapters")

        LOGGER.info("Set directory")
        if params["savedir"] == ":autoChoice:":
            params["savedir"] = utils.ask_directory()

        if params["savedir"] is not None:
            params["savedir"] = pathlib.Path(params["savedir"]).resolve()

        LOGGER.info("Start downloading")

        _counter = 0
        while True:

            LOGGER.info("Attempt %d", (_counter + 1))

            try:
                filenames = download(*namespace.urls, **params)
            except Exception as ex:
                if _counter >= restart_attempts:
                    raise
                LOGGER.exception(ex)
            else:

                LOGGER.info("Success")

                if split_to_chapters:

                    LOGGER.info("Start splitting")

                    for fn in filenames:

                        LOGGER.info("Split %s", fn)
                        outdir = fn.with_suffix("")

                        try:
                            chapters = tuple(
                                audiobook_split_ffmpeg.compute_workitems(
                                    fn,
                                    outdir=outdir
                                )
                            )
                        except Exception:
                            LOGGER.info("No chapters was found. Skip this")
                            continue

                        try:

                            LOGGER.info("Found %d chapters", len(chapters))
                            for i, chapt in enumerate(chapters, 1):
                                LOGGER.info(
                                    "Extract %d chapter: %s",
                                    i,
                                    pathlib.Path(chapt.outfile).name
                                )

                                audiobook_split_ffmpeg.ffmpeg_split_chapter(chapt)

                        except Exception as ex:
                            LOGGER.exception(ex)
                            LOGGER.info("Error. Skip this")
                            if outdir.is_dir():
                                shutil.rmtree(outdir, ignore_errors=True)
                            continue

                        else:
                            LOGGER.info("Success. Delete original")
                            fn.unlink(missing_ok=True)
                            LOGGER.info("Successfully splitted")

                break

            LOGGER.info("Wait for the next attempt")
            time.sleep((1.5 ** float(_counter)))
            _counter += 1

    except Exception as ex:
        LOGGER.exception(ex)

    finally:
        os.system("pause")


def get_available_services():
    return ", ".join(
        sorted(
            frozenset(
                map(lambda a: a.ie_key(), yt_dlp.extractor.list_extractors())
            )
        )
    )


if __name__ == "__main__":
    main()
