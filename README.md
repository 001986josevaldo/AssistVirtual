Assistente de Voz em Python

Assistente de voz que ouve comandos, anota lembretes, lê anotações, e executa ações (ex.: abrir páginas, rodar modelos de áudio/emoção). Projeto pensado para rodar em Linux, mas compatível com Windows/macOS.

Recursos

Ativação por palavra-chave (ex.: “Bia …”)

Comandos de fala → ação (abrir site, tocar áudio, etc.)

Anotar e ler lembretes com carimbo de data/hora

Pipeline de reconhecimento de fala (SpeechRecognition + Google/Offline)

Classificação de áudio (ex.: modo “emoção”) com Librosa/TensorFlow (opcional)

TTS (síntese de voz) para respostas

Estrutura de projeto robusta com caminhos portáveis (pathlib)

Pré-requisitos

Python 3.10+ (recomendado 3.10/3.11)

PortAudio (para microfone): sudo apt install portaudio19-dev

Libsndfile (para Librosa/SoundFile): sudo apt install libsndfile1

(Opcional) CUDA/cuDNN se for usar modelos acelerados por GPU

Comandos de voz (exemplos)

“Bia, nova anotação” → grava sua fala em anotacao.txt

“Bia, ler lembretes” → lê cada linha já anotada

“Bia, modo de emoção” → roda o classificador de áudio

“Bia, abrir Google” → abre navegador (ex.: open_in_chrome)


Licença

MIT License — use, modifique e distribua com atribuição.

Desenvolvido por:
Josevaldo Moreira / josevaldomr@gmail.com