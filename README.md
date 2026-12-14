# Altean

An astronomy and study companion built with a Raspberry Pi 3B+, a 3.5-inch touchscreen, and an ESP32 button controller. Altean combines a sky map for Düzce, a Pomodoro timer, and a three-track study music player in a 480 × 320 space-themed interface.

![Altean running on the touchscreen](assets/altean.gif)

## Features

- **Sky Map:** plots selected bright stars and constellations using the current time and Düzce's coordinates (41.087542° N, 31.1233° E). Swipe or use the controls to change viewing direction; tap a star for its approximate altitude.
- **Study Timer:** 25-minute focus and 5-minute break modes with start, pause, and reset.
- **Study Music:** select, pause, and skip among three locally stored MP3 files. Playback continues when you visit the timer.
- **ESP32 controls:** button commands sent to the Pi over USB serial for menu navigation and page controls.
- **Original art:** the small character displayed in the application is [my own drawing on Pixilart](https://www.pixilart.com/art/avatar-cfr20926662cb3aws3?ft=profile-gallery&ft_id=c28c981aca46076&ft_sort=&ft_search=) ([avatar.png](avatar.png) in this repository). It is part of the app interface and is intentionally not displayed in this README.

The sky map uses a fixed location and a manually selected viewing direction. It does not currently track the physical orientation of the device.

## Screens

| Home | Sky Map |
| --- | --- |
| ![Altean home menu](assets/alteanmenu.jpg) | ![Sky map](assets/alteanskymap.jpg) |

| Focus timer | Break timer | Music |
| --- | --- | --- |
| ![Focus timer](assets/alteantime.jpg) | ![Break timer](assets/alteanbreak.jpg) | ![Study music](assets/alteansong.jpg) |

## ESP32 controller

![ESP32 button controller](assets/esp32.jpg)

## Hardware and software

- Raspberry Pi 3B+ running Debian Linux and Python 3
- 3.5-inch 480 × 320 SPI touchscreen with XPT2046 touch controller
- ESP32 connected by USB serial, with two physical buttons
- Pygame 2.6.1 and pyserial for the Pi application

The main application is `main.py`; `audio.py` provides ambient sound and `controller.py` reads ESP32 commands. The ESP32 firmware should be included alongside the Pi code when publishing the complete build.

## Run

Install the Python dependencies and start Altean from the project directory:

```bash
python3 -m pip install pygame pyserial
python3 main.py --port /dev/serial/by-id/YOUR_ESP32_SERIAL_DEVICE
```

The serial device name varies by USB adapter. You can also start the app without `--port` to use touch or keyboard controls.

For the music player, put your own legally obtained files in `music/` with these exact names:

```text
music/Feels Like Home.mp3
music/Mi Buen Amor.mp3
music/Touch the Sky.mp3
```

Music files are excluded from this repository. Altean runs without them; the music screen will report a missing file when you try to play one.

## Controls

On the menu, use the touchscreen or press `1`, `2`, or `3` for Sky Map, Study Timer, or Study Music. `Esc` returns to the menu. On the music page, `Space` toggles playback and the right arrow skips to the next song. With the ESP32 controller, `NEXT` moves through menu choices, `SELECT` opens the selected page, and `BACK` returns to the menu. On the music page, `NEXT` skips tracks and `SELECT` toggles playback.

## Notes

Altean is an ongoing personal embedded systems project. The original ESP32 [Study Companion Pomodoro Timer](https://github.com/dilantok/Study-Companion-Pomodoro-Timer) inspired the timer feature.
