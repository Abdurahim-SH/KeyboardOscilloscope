import numpy as np
import sounddevice as sd
import pygame
import sys
import threading

# ============================================================
# AUDIO SETUP
# ============================================================

SAMPLE_RATE = 44100
BUFFER_SIZE = 1024
AMPLITUDE = 0.15       

active_frequencies = set()
lock = threading.Lock()

def audio_callback(outdata, frames, time_info, status):
    t = np.arange(frames) / SAMPLE_RATE
    if not hasattr(audio_callback, 'phase'):
        audio_callback.phase = 0.0

    signal = np.zeros(frames, dtype=np.float32)
    with lock:
        freqs = list(active_frequencies)

    for freq in freqs:
        wave = AMPLITUDE * np.sin(2 * np.pi * freq * t + audio_callback.phase)
        signal += wave

    signal = np.clip(signal, -0.8, 0.8)
    audio_callback.phase += 2 * np.pi * frames / SAMPLE_RATE
    outdata[:, 0] = signal

audio_stream = sd.OutputStream(
    samplerate=SAMPLE_RATE,
    blocksize=BUFFER_SIZE,
    channels=1,
    dtype='float32',
    callback=audio_callback,
)
audio_stream.start()

# ============================================================
# KEY-TO-FREQUENCY MAPPING
# ============================================================

KEY_TO_FREQ = {
    # Top row — High
    pygame.K_q: 1046.50, pygame.K_w: 1174.66, pygame.K_e: 1318.51, 
    pygame.K_r: 1396.91, pygame.K_t: 1567.98, pygame.K_y: 1760.00, pygame.K_u: 1975.53,

    # Middle row — Mid
    pygame.K_a: 523.25, pygame.K_s: 587.33, pygame.K_d: 659.25, 
    pygame.K_f: 698.46, pygame.K_g: 783.99, pygame.K_h: 880.00, pygame.K_j: 987.77,

    # Bottom row — Low
    pygame.K_z: 261.63, pygame.K_x: 293.66, pygame.K_c: 329.63, 
    pygame.K_v: 349.23, pygame.K_b: 392.00, pygame.K_n: 440.00, pygame.K_m: 493.88,
}

FREQ_TO_NOTE = {
    261.63: "C4", 293.66: "D4", 329.63: "E4", 349.23: "F4", 392.00: "G4", 440.00: "A4", 493.88: "B4",
    523.25: "C5", 587.33: "D5", 659.25: "E5", 698.46: "F5", 783.99: "G5", 880.00: "A5", 987.77: "B5",
    1046.50: "C6", 1174.66: "D6", 1318.51: "E6", 1396.91: "F6", 1567.98: "G6", 1760.00: "A6", 1975.53: "B6",
}

# ============================================================
# PYGAME DISPLAY SETUP
# ============================================================

pygame.init()
WIDTH, HEIGHT = 900, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("KeyboardOscilloscope — Day 07")
clock = pygame.time.Clock()

BG_COLOR = (10, 10, 18)
GRID_COLOR = (30, 30, 45)
TEXT_COLOR = (180, 180, 200)
WAVE_COLORS = [(79, 195, 247), (129, 199, 132), (255, 183, 77), (240, 98, 146), (186, 104, 200), (255, 241, 118)]
SUM_COLOR = (255, 255, 255)
ZERO_LINE_COLOR = (50, 50, 70)
FONT = pygame.font.SysFont("monospace", 14)

def generate_waveform(freq, num_points, cycles=3):
    t = np.linspace(0, cycles / freq, num_points)
    return np.sin(2 * np.pi * freq * t)

def draw_oscilloscope(surface, frequencies):
    wave_top, wave_bottom = 60, HEIGHT - 120
    wave_height = wave_bottom - wave_top
    wave_mid = wave_top + wave_height // 2
    num_points, margin_left = WIDTH - 40, 20

    pygame.draw.line(surface, ZERO_LINE_COLOR, (margin_left, wave_mid), (WIDTH - 20, wave_mid), 1)

    if not frequencies:
        text = FONT.render("Press keys Z-M, A-J, or Q-U to play", True, TEXT_COLOR)
        surface.blit(text, (margin_left, wave_mid - 10))
        return

    sum_wave = np.zeros(num_points)
    scale = wave_height * 0.2
    sorted_freqs = sorted(list(frequencies))

    for i, freq in enumerate(sorted_freqs):
        wave = generate_waveform(freq, num_points)
        sum_wave += wave
        color = WAVE_COLORS[i % len(WAVE_COLORS)]
        points = [(margin_left + x, int(wave_mid - wave[x] * scale)) for x in range(num_points)]
        pygame.draw.lines(surface, color, False, points, 1)

        note = FREQ_TO_NOTE.get(freq, f"{freq:.0f}")
        label = FONT.render(f"{note} ({freq:.0f} Hz)", True, color)
        surface.blit(label, (WIDTH - 180, wave_top + i * 20))

    max_val = max(abs(sum_wave.max()), abs(sum_wave.min()), 1)
    sum_normalized = sum_wave / max_val
    sum_points = [(margin_left + x, int(wave_mid - sum_normalized[x] * wave_height * 0.35)) for x in range(num_points)]
    pygame.draw.lines(surface, SUM_COLOR, False, sum_points, 2)

    label_sum = FONT.render(f"SUM ({len(frequencies)} waves)", True, SUM_COLOR)
    surface.blit(label_sum, (WIDTH - 180, wave_top + len(frequencies) * 20 + 10))

def draw_key_labels(surface, active_freqs):
    rows = [
        ("Low:", [pygame.K_z, pygame.K_x, pygame.K_c, pygame.K_v, pygame.K_b, pygame.K_n, pygame.K_m], 20),
        ("Mid:", [pygame.K_a, pygame.K_s, pygame.K_d, pygame.K_f, pygame.K_g, pygame.K_h, pygame.K_j], 310),
        ("High:", [pygame.K_q, pygame.K_w, pygame.K_e, pygame.K_r, pygame.K_t, pygame.K_y, pygame.K_u], 600)
    ]
    for label, keys, x_start in rows:
        surface.blit(FONT.render(label, True, TEXT_COLOR), (x_start, HEIGHT - 60))
        for i, k in enumerate(keys):
            rect = pygame.Rect(x_start + (i * 38), HEIGHT - 40, 32, 25)
            active = KEY_TO_FREQ.get(k) in active_freqs
            pygame.draw.rect(surface, (100, 200, 255) if active else (40, 40, 60), rect, border_radius=4)
            char = FONT.render(pygame.key.name(k).upper(), True, (0,0,0) if active else (150,150,150))
            surface.blit(char, (rect.x + 10, rect.y + 5))

# ============================================================
# MAIN LOOP
# ============================================================

running = True
while running:
    screen.fill(BG_COLOR)
    for event in pygame.event.get():
        if event.type == pygame.QUIT: running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE: running = False
            if event.key in KEY_TO_FREQ:
                with lock: active_frequencies.add(KEY_TO_FREQ[event.key])
        if event.type == pygame.KEYUP:
            if event.key in KEY_TO_FREQ:
                with lock: active_frequencies.discard(KEY_TO_FREQ[event.key])

    with lock: current_freqs = list(active_frequencies)
    draw_oscilloscope(screen, current_freqs)
    draw_key_labels(screen, current_freqs)
    pygame.display.flip()
    clock.tick(60)

audio_stream.stop()
pygame.quit()
