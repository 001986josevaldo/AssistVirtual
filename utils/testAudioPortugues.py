# tts_br.py
import os, time, wave, hashlib, datetime
import pygame, pyttsx3
from num2words import num2words

class TTSBR:
    """
    TTS em PT-BR com cache em WAV + reprodução via pygame mixer sem resample.
    Uso típico:
        tts = TTSBR(rate=110, volume=0.9)
        texto = f"Agora são {TTSBR.hora_em_portugues(modo='24h', extenso=True)}."
        tts.speak(texto)
    """

    def __init__(self, rate: int = 110, volume: float = 0.9,
                 cache_dir: str = "tts_cache", prefer_pt_br: bool = True):
        self.engine = pyttsx3.init()
        if prefer_pt_br:
            self._escolher_voz_ptbr(self.engine)
        self.engine.setProperty("rate", rate)
        self.engine.setProperty("volume", volume)

        self.cache_dir = cache_dir
        os.makedirs(self.cache_dir, exist_ok=True)

        self._mixer_ready = False
        self._voice_ch = None  # pygame.mixer.Channel

    # ---------- Voz PT-BR ----------
    @staticmethod
    def _escolher_voz_ptbr(engine: pyttsx3.Engine) -> None:
        vid = None
        for v in engine.getProperty("voices"):
            blob = f"{v.id} {v.name} {' '.join(map(str, getattr(v, 'languages', [])))}".lower()
            if any(tag in blob for tag in ["pt-br", "pt_br", "brazil", "portugu"]):
                vid = v.id
                break
        if vid:
            engine.setProperty("voice", vid)
        else:
            print("⚠️ Voz PT-BR não encontrada. Instale/seleciona uma (ex.: espeak-ng).")

    # ---------- Mixer compatível com o WAV ----------
    @staticmethod
    def _init_mixer_from_wav(wav_path: str):
        with wave.open(wav_path, "rb") as w:
            freq  = w.getframerate()      # 22050 / 44100 / 48000...
            ch    = w.getnchannels()      # 1 ou 2
            width = w.getsampwidth()      # 1, 2, 4 bytes
        size_map = {1: -8, 2: -16, 4: -32}  # negativo = signed
        pygame.mixer.quit()
        pygame.mixer.init(frequency=freq, size=size_map[width], channels=ch, buffer=2048)
        pygame.mixer.set_num_channels(1)  # 1 canal dedicado à fala

    # ---------- Geração de WAV com cache ----------
    def _text_to_wav(self, text: str) -> str:
        key = hashlib.md5(text.encode("utf-8")).hexdigest()
        wav_path = os.path.join(self.cache_dir, f"{key}.wav")
        if not os.path.exists(wav_path):
            # garante que nada fique na fila do engine
            self.engine.stop()
            self.engine.save_to_file(text, wav_path)
            self.engine.runAndWait()
            # aguarda o arquivo aparecer (I/O lento)
            t0 = time.time()
            while not os.path.exists(wav_path) and time.time() - t0 < 5:
                time.sleep(0.05)
        return wav_path

    # ---------- Reprodução ----------
    def speak(self, text: str, volume: float = 0.9, wait: bool = True):
        """Reproduz o texto falando em PT-BR. Se outra fala estiver tocando, interrompe."""
        wav = self._text_to_wav(text)

        if not self._mixer_ready or not pygame.mixer.get_init():
            self._init_mixer_from_wav(wav)
            self._voice_ch = pygame.mixer.Channel(0)
            self._mixer_ready = True

        snd = pygame.mixer.Sound(wav)
        snd.set_volume(max(0.0, min(1.0, volume)))

        if self._voice_ch.get_busy():
            self._voice_ch.stop()

        self._voice_ch.play(snd, fade_ms=20)
        if wait:
            while self._voice_ch.get_busy():
                pygame.time.wait(10)

    def stop(self):
        """Interrompe a fala atual (se houver)."""
        if self._voice_ch and self._voice_ch.get_busy():
            self._voice_ch.stop()

    # ---------- Utilitário: hora em PT ----------
    @staticmethod
    def hora_em_portugues(dt: datetime.datetime | None = None,
                          modo: str = "24h", extenso: bool = True) -> str:
        """
        Retorna uma frase com a hora em português.
        - modo: '24h' ou '12h'
        - extenso: True -> números por extenso (catorze, trinta e cinco...)
        """
        dt = dt or datetime.datetime.now()
        h, m = dt.hour, dt.minute

        periodo = ""
        if modo == "12h":
            if   0 <= h < 12: periodo = "da manhã"
            elif 12 <= h < 18: periodo = "da tarde"
            else: periodo = "da noite"
            h = h % 12 or 12

        if extenso:
            # casos especiais
            if modo == "24h" and h == 0 and m == 0:
                return "meia-noite em ponto"
            if modo == "24h" and h == 12 and m == 0:
                return "meio-dia em ponto"

            h_txt = "meia-noite" if (modo == "24h" and h == 0) else \
                    ("meio-dia" if (modo == "24h" and h == 12 and m == 0) else num2words(h, lang="pt_BR"))

            if m == 0:
                frase = f"{h_txt} em ponto" if isinstance(h_txt, str) else f"{h_txt} horas em ponto"
            elif m == 30:
                frase = f"{h_txt} e meia"
            else:
                m_txt = num2words(m, lang="pt_BR")
                horas = "hora" if (not isinstance(h_txt, str) and h == 1) else "horas"
                if isinstance(h_txt, str):
                    # meia-noite/meio-dia não levam 'horas'
                    frase = f"{h_txt} e {m_txt} minutos"
                else:
                    frase = f"{h_txt} {horas} e {m_txt} minutos"
        else:
            frase = f"{h:02d} horas e {m:02d} minutos"

        if periodo:
            frase += f" {periodo}"
        return frase
