import argparse
import math
import os
from datetime import datetime, timezone

import pygame
from audio import start_ambience
from controller import Controller


W, H = 480, 320
MUSIC = ("Feels Like Home.mp3", "Mi Buen Amor.mp3", "Touch the Sky.mp3")
MUSIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "music")

# Duzce, Turkiye
LATITUDE = 41.087542
LONGITUDE = 31.1233

FOCUS_MINUTES = 25
BREAK_MINUTES = 5

BG = (10, 10, 25)
CARD = (22, 19, 38)
GOLD = (205, 174, 133)
IVORY = (252, 244, 230)
BLUE = (149, 207, 238)
PINK = (240, 162, 195)
DIM = (168, 162, 181)

# Sağ açıklık saat, dik açıklık derece cinsinden.
STARS = {
    "Betelgeuse": (5.9195, 7.407),
    "Bellatrix": (5.4189, 6.350),
    "Mintaka": (5.5334, -0.299),
    "Alnilam": (5.6036, -1.202),
    "Alnitak": (5.6793, -1.943),
    "Saiph": (5.7959, -9.670),
    "Rigel": (5.2423, -8.202),
    "Dubhe": (11.0621, 61.751),
    "Merak": (11.0307, 56.382),
    "Phecda": (11.8972, 53.695),
    "Megrez": (12.2570, 57.033),
    "Alioth": (12.9005, 55.959),
    "Mizar": (13.3987, 54.925),
    "Alkaid": (13.7923, 49.313),
    "Caph": (0.1529, 59.150),
    "Schedar": (0.6751, 56.537),
    "Gamma Cas": (0.9451, 60.717),
    "Ruchbah": (1.4303, 60.235),
    "Segin": (1.9066, 63.670),
    "Deneb": (20.6905, 45.281),
    "Sadr": (20.3705, 40.257),
    "Gienah": (20.7702, 33.970),
    "Albireo": (19.5120, 27.960),
}

LINES = {
    "ORION": [
        ("Betelgeuse", "Bellatrix"),
        ("Bellatrix", "Mintaka"),
        ("Mintaka", "Alnilam"),
        ("Alnilam", "Alnitak"),
        ("Alnitak", "Saiph"),
        ("Saiph", "Rigel"),
        ("Rigel", "Mintaka"),
        ("Betelgeuse", "Alnitak"),
    ],
    "BIG DIPPER": [
        ("Dubhe", "Merak"),
        ("Merak", "Phecda"),
        ("Phecda", "Megrez"),
        ("Megrez", "Dubhe"),
        ("Megrez", "Alioth"),
        ("Alioth", "Mizar"),
        ("Mizar", "Alkaid"),
    ],
    "CASSIOPEIA": [
        ("Caph", "Schedar"),
        ("Schedar", "Gamma Cas"),
        ("Gamma Cas", "Ruchbah"),
        ("Ruchbah", "Segin"),
    ],
    "CYGNUS": [
        ("Deneb", "Sadr"),
        ("Sadr", "Albireo"),
        ("Sadr", "Gienah"),
    ],
}


def write(surface, font, message, colour, x, y, centered=False):
    image = font.render(message, True, colour)
    rectangle = image.get_rect()
    if centered:
        rectangle.center = (x, y)
    else:
        rectangle.topleft = (x, y)
    surface.blit(image, rectangle)


def sparkle(surface, x, y, colour, radius=4):
    pygame.draw.line(surface, colour, (x-radius, y), (x+radius, y), 1)
    pygame.draw.line(surface, colour, (x, y-radius), (x, y+radius), 1)
    pygame.draw.circle(surface, IVORY, (x, y), 1)


def background(surface, tick):
    surface.fill(BG)
    glow = pygame.Surface((W, H), pygame.SRCALPHA)
    pygame.draw.circle(glow, (84, 54, 126, 26), (240, 160), 145)
    pygame.draw.circle(glow, (53, 65, 125, 22), (60, 275), 95)
    surface.blit(glow, (0, 0))

    for i in range(105):
        x = (i * 173 + 43) % W
        y = (i * 97 + 29) % H
        pulse = math.sin(tick / 630 + i * 2.3)
        brightness = int(120 + 95 * (pulse + 1) / 2)
        colour = (brightness, brightness, min(255, brightness + 12))
        if i % 19 == 0:
            sparkle(surface, x, y, colour, 3)
        else:
            pygame.draw.circle(surface, colour, (x, y), 1)


def framed_button(surface, font, label, rect, selected=False):
    fill = (52, 41, 65) if selected else (36, 31, 53)
    pygame.draw.rect(surface, fill, rect, border_radius=11)
    pygame.draw.rect(surface, GOLD, rect, 2, border_radius=11)
    sparkle(surface, rect.left + 25, rect.centery, GOLD, 4)
    sparkle(surface, rect.right - 25, rect.centery, GOLD, 4)
    write(surface, font, label, IVORY, rect.centerx, rect.centery, True)


def star_alt_az(ra_hours, dec_degrees, now):
    """Approximate apparent direction of a bright star from our location."""
    jd = now.timestamp() / 86400 + 2440587.5
    days = jd - 2451545.0
    sidereal = (280.46061837 + 360.98564736629 * days
                + LONGITUDE) % 360
    hour_angle = math.radians(
        (sidereal - ra_hours * 15 + 180) % 360 - 180
    )
    lat = math.radians(LATITUDE)
    dec = math.radians(dec_degrees)

    east = -math.cos(dec) * math.sin(hour_angle)
    north = (math.sin(dec) * math.cos(lat)
             - math.cos(dec) * math.cos(hour_angle) * math.sin(lat))
    up = (math.sin(dec) * math.sin(lat)
          + math.cos(dec) * math.cos(hour_angle) * math.cos(lat))

    altitude = math.degrees(math.asin(max(-1, min(1, up))))
    azimuth = math.degrees(math.atan2(east, north)) % 360
    return altitude, azimuth


def menu(surface, fonts, tick, avatar, selected_menu):
    background(surface, tick)
    serif, normal, small, big = fonts

    pygame.draw.circle(surface, GOLD, (W//2, 157), 175, 1)
    pygame.draw.circle(surface, (111, 91, 103), (W//2, 157), 149, 1)

    panel = pygame.Surface((390, 258), pygame.SRCALPHA)
    pygame.draw.rect(
        panel, (20, 17, 35, 233), panel.get_rect(), border_radius=24
    )
    surface.blit(panel, (45, 30))
    pygame.draw.rect(
        surface, GOLD, (45, 30, 390, 258), 2, border_radius=24
    )
    pygame.draw.rect(
        surface, (107, 86, 105), (52, 37, 376, 244),
        1, border_radius=20
    )

    if avatar:
        sway = int(math.sin(tick / 450) * 9)
        bounce = int(abs(math.sin(tick / 225)) * 5)
        surface.blit(avatar, (W//2 - 36 + sway, 35 + bounce))

    write(surface, serif, "ALTEAN", IVORY, W//2, 127, True)

    sky = pygame.Rect(82, 151, 316, 39)
    timer = pygame.Rect(82, 198, 316, 39)
    music = pygame.Rect(82, 245, 316, 39)
    framed_button(surface, normal, "SKY MAP", sky,
                  selected_menu == "sky")
    framed_button(surface, normal, "STUDY TIMER", timer,
                  selected_menu == "timer")
    framed_button(surface, normal, "STUDY MUSIC", music,
                  selected_menu == "music")
    return {"sky": sky, "timer": timer, "music": music}


def music_page(surface, fonts, tick, track, playing, message):
    background(surface, tick)
    serif, normal, small, big = fonts
    write(surface, serif, "STUDY MUSIC", IVORY, 18, 9)
    write(surface, small, "BACK", PINK, 423, 17)
    rows = []
    for index, name in enumerate(MUSIC):
        rect = pygame.Rect(39, 65 + index * 53, 402, 44)
        framed_button(surface, small, name[:-4], rect, index == track)
        rows.append(rect)
    toggle = pygame.Rect(42, 240, 180, 48)
    next_track = pygame.Rect(258, 240, 180, 48)
    framed_button(surface, small, "PAUSE" if playing else "PLAY", toggle)
    framed_button(surface, small, "NEXT", next_track)
    if message:
        write(surface, small, message, PINK, W//2, 306, True)
    return {"rows": rows, "toggle": toggle, "next": next_track}


def sky_map(surface, fonts, tick, direction, selected_star=None):
    background(surface, tick)
    serif, normal, small, big = fonts
    now = datetime.now(timezone.utc)
    local_time = datetime.now().strftime("%d %b %H:%M")

    write(surface, serif, "SKY MAP", IVORY, 18, 9)
    write(surface, small, "BACK", PINK, 423, 17)
    write(surface, small, f"DUZCE  {local_time}   |   {direction:03d} deg",
          BLUE, 18, 46)

    pygame.draw.line(surface, GOLD, (18, 271), (462, 271), 1)
    write(surface, small, "HORIZON", DIM, 20, 248)

    positions = {}
    for name, (ra, dec) in STARS.items():
        altitude, azimuth = star_alt_az(ra, dec, now)
        difference = (azimuth - direction + 180) % 360 - 180
        if altitude <= 0 or abs(difference) > 65:
            continue

        x = W//2 + difference * 3.2
        y = 267 - altitude * 2.5
        if 8 < x < 472 and 71 < y < 270:
            positions[name] = (int(x), int(y))

    for constellation, connections in LINES.items():
        for first, second in connections:
            if first in positions and second in positions:
                pygame.draw.line(
                    surface, GOLD, positions[first], positions[second], 1
                )
        visible = {star for pair in connections for star in pair
                   if star in positions}
        if len(visible) >= 3:
            center_x = sum(positions[s][0] for s in visible) // len(visible)
            center_y = sum(positions[s][1] for s in visible) // len(visible)
            write(surface, small, constellation, BLUE,
                  max(10, min(center_x - 35, 355)),
                  max(72, center_y - 34))

    for name, point in positions.items():
        pygame.draw.circle(surface, (120, 164, 206), point, 6)
        pygame.draw.circle(surface, PINK if name == selected_star else IVORY,
                           point, 3 if name == selected_star else 2)
        if name in ("Betelgeuse", "Rigel", "Dubhe", "Deneb"):
            write(surface, small, name, IVORY,
                  min(point[0] + 7, 395), point[1] - 16)

    write(surface, small, "<", IVORY, 24, 285)
    detail = "SWIPE TO EXPLORE" if selected_star not in positions else (
        f"{selected_star}  |  "
        f"{star_alt_az(*STARS[selected_star], now)[0]:.0f} deg above horizon"
    )
    write(surface, small, detail, DIM, W//2, 294, True)
    write(surface, small, ">", IVORY, 444, 285)
    return positions


def timer_page(surface, fonts, tick, remaining, running, mode):
    background(surface, tick)
    serif, normal, small, big = fonts

    panel = pygame.Surface((440, 247), pygame.SRCALPHA)
    pygame.draw.rect(
        panel, (20, 17, 35, 226), panel.get_rect(), border_radius=20
    )
    surface.blit(panel, (20, 56))
    pygame.draw.rect(surface, GOLD, (20, 56, 440, 247),
                     1, border_radius=20)

    write(surface, serif, "STUDY TIMER", IVORY, 18, 9)
    write(surface, small, "BACK", PINK, 423, 17)

    mode_rect = pygame.Rect(45, 70, 170, 34)
    framed_button(surface, small, mode.upper(), mode_rect)

    minutes, seconds = divmod(math.ceil(remaining), 60)
    write(surface, big, f"{minutes:02d}:{seconds:02d}",
          IVORY, W//2, 160, True)

    status = "DONE!" if remaining <= 0 else (
        "FOCUS" if mode == "Focus" else "TAKE A BREATH"
    )
    if not running and remaining > 0:
        status += "  -  PAUSED"
    write(surface, small, status, BLUE, W//2, 207, True)

    toggle = pygame.Rect(45, 235, 175, 48)
    reset = pygame.Rect(260, 235, 175, 48)
    framed_button(surface, normal, "PAUSE" if running else "START", toggle)
    framed_button(surface, normal, "RESET", reset)
    return {"mode": mode_rect, "toggle": toggle, "reset": reset}


def load_avatar():
    try:
        image = pygame.image.load("avatar.png").convert_alpha()
        return pygame.transform.scale(image, (72, 72))
    except (FileNotFoundError, pygame.error):
        print("avatar.png bulunamadi; avatar olmadan devam ediliyor.")
        return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--preview", choices=("menu", "sky", "timer", "music"),
        help="Save this screen to preview.png without opening a window"
    )
    parser.add_argument("--port", default=None, help="ESP32 serial port")
    args = parser.parse_args()

    if args.preview:
        os.environ["SDL_VIDEODRIVER"] = "dummy"

    pygame.mixer.pre_init(22050, -16, 1, 512)
    pygame.init()
    surface = pygame.display.set_mode(
        (W, H), 0 if args.preview else pygame.FULLSCREEN
    )
    pygame.display.set_caption("Altean")

    fonts = (
        pygame.font.SysFont("serif", 26, bold=True),
        pygame.font.SysFont("sans", 23, bold=True),
        pygame.font.SysFont("sans", 16),
        pygame.font.SysFont("sans", 75, bold=True),
    )
    
    avatar = load_avatar()
    controller = Controller(args.port) if not args.preview else None
    ambience = start_ambience() if not args.preview else None
    track = 0
    playing = False
    paused = False
    music_message = ""

    def play_track(index):
        nonlocal track, playing, paused, music_message
        track = index % len(MUSIC)
        path = os.path.join(MUSIC_DIR, MUSIC[track])
        if not os.path.isfile(path):
            playing = False
            music_message = "MP3 NOT FOUND"
            return
        try:
            if ambience is not None and hasattr(ambience, "stop"):
                ambience.stop()
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(0.65)
            pygame.mixer.music.play()
            playing = True
            paused = False
            music_message = ""
        except pygame.error as error:
            playing = False
            music_message = "AUDIO ERROR"
            print(f"Could not play {path}: {error}")

    def toggle_music():
        nonlocal playing, paused
        if playing:
            pygame.mixer.music.pause()
            playing = False
            paused = True
        elif paused:
            pygame.mixer.music.unpause()
            playing = True
            paused = False
        else:
            play_track(track)
    selected_menu = "sky"
    clock = pygame.time.Clock()

    page = args.preview or "menu"
    direction = 180
    selected_star = None
    mode = "Focus"
    remaining = FOCUS_MINUTES * 60.0
    running = False
    press_start = None

    while True:
        elapsed = clock.tick(30) / 1000
        tick = pygame.time.get_ticks()

        if running:
            remaining = max(0.0, remaining - elapsed)
            if remaining == 0:
                running = False

        if page == "menu":
            areas = menu(surface, fonts, tick, avatar, selected_menu)
        elif page == "sky":
            visible_stars = sky_map(surface, fonts, tick, direction,
                                    selected_star)
        elif page == "timer":
            areas = timer_page(
                surface, fonts, tick, remaining, running, mode
            )
        else:
            areas = music_page(surface, fonts, tick, track, playing,
                               music_message)

        pygame.display.flip()

        if args.preview:
            pygame.image.save(surface, "preview.png")
            print(f"{args.preview} preview saved to preview.png")
            break
        if playing and not pygame.mixer.music.get_busy():
            play_track(track + 1)
        if controller:
            for command in controller.read_commands():
                if command == "BACK":
                    page = "menu"

                elif page == "menu":
                    if command == "NEXT":
                        order = ("sky", "timer", "music")
                        selected_menu = order[(order.index(selected_menu) + 1)
                                              % len(order)]
                    elif command == "SELECT":
                        page = selected_menu

                elif page == "sky":
                    if command == "NEXT":
                        direction = (direction - 15) % 360
                    elif command == "SELECT":
                        direction = (direction + 15) % 360

                elif page == "timer":
                    if command == "NEXT":
                        mode = "Break" if mode == "Focus" else "Focus"
                        remaining = (
                            FOCUS_MINUTES if mode == "Focus"
                            else BREAK_MINUTES
                        ) * 60.0
                        running = False
                    elif command == "SELECT":
                        if remaining <= 0:
                            remaining = (
                                FOCUS_MINUTES if mode == "Focus"
                                else BREAK_MINUTES
                            ) * 60.0
                        running = not running
                elif page == "music":
                    if command == "NEXT":
                        play_track(track + 1)
                    elif command == "SELECT":
                        toggle_music()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.mixer.music.stop()
                if controller:
                    controller.close()
                pygame.quit()
                return

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    page = "menu"
                elif page == "menu" and event.key == pygame.K_1:
                    page = "sky"
                elif page == "menu" and event.key == pygame.K_2:
                    page = "timer"
                elif page == "menu" and event.key == pygame.K_3:
                    page = "music"
                elif page == "music" and event.key == pygame.K_SPACE:
                    toggle_music()
                elif page == "music" and event.key == pygame.K_RIGHT:
                    play_track(track + 1)
                elif page == "sky" and event.key == pygame.K_LEFT:
                    direction = (direction - 15) % 360
                elif page == "sky" and event.key == pygame.K_RIGHT:
                    direction = (direction + 15) % 360
                elif page == "timer" and event.key == pygame.K_SPACE:
                    if remaining <= 0:
                        remaining = (
                            FOCUS_MINUTES if mode == "Focus"
                            else BREAK_MINUTES
                        ) * 60.0
                    running = not running

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                press_start = event.pos

            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                x, y = event.pos

                if page == "menu":
                    if areas["sky"].collidepoint(x, y):
                        page = "sky"
                    elif areas["timer"].collidepoint(x, y):
                        page = "timer"
                    elif areas["music"].collidepoint(x, y):
                        page = "music"

                elif x > 390 and y < 55:
                    page = "menu"

                elif page == "sky" and press_start:
                    movement = x - press_start[0]
                    if abs(movement) > 20:
                        direction = (direction - movement // 3) % 360
                    elif y > 275:
                        direction = (
                            direction + (15 if x > W//2 else -15)
                        ) % 360
                    else:
                        closest = min(
                            visible_stars,
                            key=lambda name: (
                                visible_stars[name][0] - x
                            ) ** 2 + (visible_stars[name][1] - y) ** 2,
                            default=None,
                        )
                        if closest and math.dist(visible_stars[closest],
                                                 (x, y)) < 22:
                            selected_star = closest

                elif page == "timer":
                    if areas["mode"].collidepoint(x, y):
                        mode = "Break" if mode == "Focus" else "Focus"
                        remaining = (
                            FOCUS_MINUTES if mode == "Focus"
                            else BREAK_MINUTES
                        ) * 60.0
                        running = False
                    elif areas["toggle"].collidepoint(x, y):
                        if remaining <= 0:
                            remaining = (
                                FOCUS_MINUTES if mode == "Focus"
                                else BREAK_MINUTES
                            ) * 60.0
                        running = not running
                    elif areas["reset"].collidepoint(x, y):
                        remaining = (
                            FOCUS_MINUTES if mode == "Focus"
                            else BREAK_MINUTES
                        ) * 60.0
                        running = False

                elif page == "music":
                    for index, row in enumerate(areas["rows"]):
                        if row.collidepoint(x, y):
                            play_track(index)
                            break
                    else:
                        if areas["toggle"].collidepoint(x, y):
                            toggle_music()
                        elif areas["next"].collidepoint(x, y):
                            play_track(track + 1)

                press_start = None

    pygame.quit()


if __name__ == "__main__":
    main()
