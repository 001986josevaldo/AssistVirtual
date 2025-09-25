# requisitos:
# pip install pyttsx3 pygame

import os, time, wave, hashlib
import pygame
import pyttsx3

# --- init únicos (fora da função, para não re-inicializar a cada chamada) ---
_ENGINE = pyttsx3.init()
_ENGINE.setProperty("rate", 90)    # velocidade
_ENGINE.setProperty("volume", 0.8)  # 0.0 a 1.0
_CACHE_DIR = "tts_cache"
os.makedirs(_CACHE_DIR, exist_ok=True)

_MIXER_READY = False
_VOICE_CH = None  # canal dedicado à fala (evita "segunda voz")

def _init_mixer_from_wav(wav_path: str):
    """Casa o mixer com a taxa/canais/profundidade do WAV (evita resample/distorção)."""
    with wave.open(wav_path, "rb") as w:
        freq  = w.getframerate()   # ex.: 22050/44100/48000
        ch    = w.getnchannels()   # 1 ou 2
        width = w.getsampwidth()   # bytes: 1,2,4
    size_map = {1: -8, 2: -16, 4: -32}  # negativo = signed
    pygame.mixer.quit()
    pygame.mixer.init(frequency=freq, size=size_map[width], channels=ch, buffer=2048)
    pygame.mixer.set_num_channels(1)    # um canal exclusivo pra fala

def _text_to_wav(text: str) -> str:
    """Gera (ou reutiliza) um WAV para o texto e retorna o caminho."""
    key = hashlib.md5(text.encode("utf-8")).hexdigest()
    wav_path = os.path.join(_CACHE_DIR, f"{key}.wav")
    if not os.path.exists(wav_path):
        _ENGINE.stop()                     # garante que não vai falar pelo speaker
        _ENGINE.save_to_file(text, wav_path)
        _ENGINE.runAndWait()               # bloqueia até salvar
        # aguarda aparecer (I/O lento em alguns FS)
        t0 = time.time()
        while not os.path.exists(wav_path) and time.time() - t0 < 5:
            time.sleep(0.05)
    return wav_path

def speak(text: str):
    """Sintetiza com pyttsx3 -> WAV e reproduz com pygame (sem eco/distorção)."""
    global _MIXER_READY, _VOICE_CH

    wav = _text_to_wav(text)

    if not _MIXER_READY or not pygame.mixer.get_init():
        _init_mixer_from_wav(wav)
        _VOICE_CH = pygame.mixer.Channel(0)
        _MIXER_READY = True

    snd = pygame.mixer.Sound(wav)
    snd.set_volume(0.7)  # margem contra clipping na mixagem

    # evita “segunda voz” (sobreposição)
    if _VOICE_CH.get_busy():
        _VOICE_CH.stop()

    _VOICE_CH.play(snd, fade_ms=20)
    while _VOICE_CH.get_busy():
        pygame.time.wait(10)

speak("Olá! Agora o áudio é tocado pelo pygame.")
