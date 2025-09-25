import os, hashlib, time, wave
import pygame, pyttsx3

def init_mixer_from_wav(wav_path):
    #with wave.open(wav_path, "rb") as w:
        #freq  = w.getframerate()      # 22050 / 44100 / 48000...
        #ch    = w.getnchannels()      # 1 ou 2
        #width = w.getsampwidth()      # 1, 2, 4 bytes
    size_map = {1: -8, 2: -16, 4: -32}  # negativo = signed
    pygame.mixer.quit()

    freq, ch, width = 44100, 2, 2  # valores seguros padrão
    pygame.mixer.init(frequency=freq, size=size_map[width], channels=ch, buffer=2048)
    print(f"⚙️ Mixer iniciado: {freq} Hz, {ch} canais, {width*8} bits")
    pygame.mixer.set_num_channels(2)    # 👉 só 1 canal para não sobrepor falas

# --- TTS & cache
engine = pyttsx3.init()
engine.setProperty('rate', 100)
engine.setProperty('volume', 0.7)

CACHE_DIR = "tts_cache"
os.makedirs(CACHE_DIR, exist_ok=True)

def _text_to_wav(text: str) -> str:
    key = hashlib.md5(text.encode("utf-8")).hexdigest()
    wav_path = os.path.join(CACHE_DIR, f"{key}.wav")
    if not os.path.exists(wav_path):
        engine.stop()                      # 👉 garante que nada esteja na fila para "falar"
        engine.save_to_file(text, wav_path)
        engine.runAndWait()                # só grava o WAV
    return wav_path

# --- reprodução
VOICE_CH = None
_mixer_ready = False

def speak(text: str):
    global VOICE_CH, _mixer_ready
    wav = _text_to_wav(text)

    if not _mixer_ready or not pygame.mixer.get_init():
        init_mixer_from_wav(wav)
        VOICE_CH = pygame.mixer.Channel(0)
        _mixer_ready = True

    snd = pygame.mixer.Sound(wav)
    snd.set_volume(0.7)

    # 👉 evita “segunda voz”: pare qualquer fala em andamento
    if VOICE_CH.get_busy():
        VOICE_CH.stop()

    VOICE_CH.play(snd, fade_ms=0)  # fade-in curto ajuda a evitar “pops”
    while VOICE_CH.get_busy():
        pygame.time.wait(10)

if __name__ == "__main__":
    speak("Olá, Teste sem eco nem voz duplicada.")
