import math
from array import array

import pygame


def start_ambience():
    if not pygame.mixer.get_init():
        print("Ses aygiti bulunamadi; sessiz devam ediliyor.")
        return None

    sample_rate = 22050
    samples = array("h")

    for index in range(sample_rate * 4):
        t = index / sample_rate
        wave = (
            0.56 * math.sin(2 * math.pi * 110 * t)
            + 0.28 * math.sin(2 * math.pi * 165 * t)
            + 0.16 * math.sin(2 * math.pi * 220 * t)
        )
        pulse = 0.65 + 0.20 * math.sin(2 * math.pi * t / 4)
        samples.append(int(32767 * 0.08 * pulse * wave))

    sound = pygame.mixer.Sound(buffer=samples.tobytes())
    sound.set_volume(0.35)
    sound.play(loops=-1)
    return sound