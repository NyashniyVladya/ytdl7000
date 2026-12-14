
# Extension for easy downloading videos from many video hostings (e.g. YouTube, etc.) for chromium browsers, based on 'yt-dlp'.

> [!IMPORTANT]
> Before installing, make sure that your PC has `Python` 3.14 or higher and `ffmpeg`.
> To download correctly from YouTube, it is also recommended to install NodeJS or Deno.

## How to use it:

1. Launch the terminal (or command prompt)

1. Run the following commands:
    ```bash
    pip cache purge
    ```
    ```bash
    pip install -Ur https://raw.githubusercontent.com/NyashniyVladya/ytdl7000/refs/heads/main/requirements.txt
    ```
    ```bash
    pip install -U https://github.com/NyashniyVladya/ytdl7000/archive/refs/heads/main.zip
    ```
    ```bash
    ytdl7000_install_ext
    ```

1. After the installation is complete, the folder `~/ytdl7000_ext` (on Windows `%userprofile%\\ytdl7000_ext`) will appear - install it as an extension in your chromium browser (instructions below)
1. On the page with the desired video/channel/playlist, click on the extension icon and select the desired download options

### How to install an extension in chromium:

1. Open the address `chrome://extensions` (in Yandex browser `browser://extensions`)
1. Enable developer mode in the upper-right corner
1. Select "Load Unpacked" button
1. Choose `~/ytdl7000_ext` (on Windows `%userprofile%\\ytdl7000_ext`) folder



--------------------------



# Расширение для удобной загрузки видео с множества площадок (YouTube и пр.) для chromium браузеров, основанное на `yt-dlp`.

> [!IMPORTANT]
> Перед установкой убедитесь, что на ПК установлен `Python` версии 3.14 или выше и `ffmpeg`.
> Для корректного скачивания с YouTube так же рекомендуется установить NodeJS или Deno.

## Как использовать:

1. Открыть терминал (командную строку)

1. Запустить следующие команды:
    ```bash
    pip cache purge
    ```
    ```bash
    pip install -Ur https://raw.githubusercontent.com/NyashniyVladya/ytdl7000/refs/heads/main/requirements.txt
    ```
    ```bash
    pip install -U https://github.com/NyashniyVladya/ytdl7000/archive/refs/heads/main.zip
    ```
    ```bash
    ytdl7000_install_ext
    ```


1. По окончании установки появится папка `~/ytdl7000_ext` (На Windows `%userprofile%\\ytdl7000_ext`) - установить её как расширение в вашем chromium браузере (инструкция ниже)
1. На странице с нужным видео/каналом/плейлистом нажать на иконку расширения и выбрать нужные опции загрузки

### Как установить расширение в chromium:

1. Открыть в браузере адрес `chrome://extensions` (в Яндекс браузере `browser://extensions`)
1. Включить в правом верхнем углу режим разработчика
1. Выбрать пункт "Загрузить распакованное расширение"
1. Указать папку `~/ytdl7000_ext` (На Windows `%userprofile%\\ytdl7000_ext`)
