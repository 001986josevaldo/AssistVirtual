# arquivo: reconhecedor_emocao.py

from pathlib import Path
from typing import Tuple

import numpy as np
import tensorflow as tf
import librosa
import matplotlib.pyplot as plt

class EmotionRecognizer:
    """
    Uma classe para carregar um modelo de reconhecimento de emoção de fala
    e prever a emoção em um arquivo de áudio.
    """
    
    MODEL_TYPES = ['EMOÇÃO']
    
    def __init__(self, model_type: str = 'EMOÇÃO'):
        """
        Inicializa o reconhecedor carregando o modelo especificado.
        
        :param model_type: O tipo de modelo a ser carregado. Atualmente, suporta apenas 'EMOÇÃO'.
        """
        if model_type not in self.MODEL_TYPES:
            raise ValueError(f"Tipo de modelo desconhecido: {model_type}. Tipos suportados: {self.MODEL_TYPES}")

        self.model, self.labels, self.sample_rate = self._load_model(model_type)

    def _load_model(self, model_type: str) -> Tuple[tf.keras.Model, list, int]:
        """
        Carrega o modelo, o dicionário de rótulos e a taxa de amostragem.
        Método privado auxiliar.
        """
        if model_type == 'EMOÇÃO':
            # Certifique-se de que o caminho para o modelo está correto
            model_path = Path('models/speech_emotion_recognition.hdf5')
            if not model_path.exists():
                raise FileNotFoundError(f"Arquivo do modelo não encontrado em: {model_path}")
                
            model = tf.keras.models.load_model(model_path)
            model_dict = sorted(['neutra', 'calma', 'feliz', 'triste', 'nervosa', 'medo', 'nojo', 'surpreso'])
            sample_rate = 48000
        
        print("✅ Modelo de Emoção carregado com sucesso!")
        return model, model_dict, sample_rate

    def predict_emotion(self, audio_path: str, plot: bool = False) -> Tuple[int, str]:
        """
        Prevê a emoção predominante em um arquivo de áudio.

        :param audio_path: O caminho para o arquivo de áudio (.wav, .mp3, etc.).
        :param plot: Se True, exibe um gráfico de barras para cada segmento de áudio.
        :return: Uma tupla contendo a contagem da emoção mais frequente e o nome da emoção.
        """
        results = []
        try:
            # Carrega o áudio com a taxa de amostragem que o modelo espera
            wav_data, _ = librosa.load(audio_path, sr=self.sample_rate)
        except Exception as e:
            print(f"Erro ao carregar o áudio: {e}")
            return (0, "erro_ao_carregar")

        # 1. Remove o silêncio do início e do fim
        clip, _ = librosa.effects.trim(wav_data, top_db=60, frame_length=512, hop_length=64)
        
        # 2. Divide o áudio em segmentos de 1 segundo
        frames = tf.signal.frame(clip, self.sample_rate, self.sample_rate, pad_end=True, pad_value=0)
        
        for i, data in enumerate(frames.numpy()):
            # 3. Extrai as características MFCC
            mfccs_features = librosa.feature.mfcc(y=data, sr=self.sample_rate, n_mfcc=40)
            mfccs_scaled_features = np.mean(mfccs_features.T, axis=0)
            
            # 4. Prepara os dados para o modelo (reshape)
            mfccs_scaled_features = mfccs_scaled_features.reshape(1, -1, 1)

            # 5. Faz a predição
            predictions = self.model.predict(mfccs_scaled_features, batch_size=32, verbose=0)
            
            if plot:
                plt.figure(figsize=(10, 4))
                plt.barh(self.labels, predictions[0])
                plt.title(f'Previsão para o Segmento {i+1}')
                plt.tight_layout()
                plt.show()

            # 6. Obtém o rótulo da emoção
            predicted_index = predictions.argmax(axis=1)[0]
            predicted_emotion = self.labels[predicted_index]
            results.append(predicted_emotion)

        # 7. Retorna a emoção que mais apareceu
        if not results:
            return (0, "nenhuma_emocao_detectada")
            
        count_results = [[results.count(x), x] for x in set(results)]
        return max(count_results)

# --- Bloco de Teste ---
# Este código só será executado se você rodar este arquivo diretamente (python reconhecedor_emocao.py)
if __name__ == '__main__':
    # Exemplo de como usar a classe
    try:
        # 1. Crie uma instância do reconhecedor
        recognizer = EmotionRecognizer(model_type='EMOÇÃO')
        
        # 2. Defina o caminho para o seu arquivo de áudio de teste
        # (crie um arquivo de teste ou use um que você já tenha)
        audio_file = 'triste.wav' # SUBSTITUA PELO CAMINHO DO SEU ÁUDIO
        
        # 3. Chame o método de previsão
        print(f"\nAnalisando o áudio: {audio_file}")
        # Mude plot=True se quiser ver os gráficos
        final_result = recognizer.predict_emotion(audio_file, plot=False) 
        
        # 4. Mostre o resultado
        print(f"\nResultado Final: A emoção mais provável é '{final_result[1].upper()}' (apareceu {final_result[0]} vez(es)).")

    except FileNotFoundError as e:
        print(f"\nERRO: {e}")
        print("Certifique-se de que o modelo 'speech_emotion_recognition.hdf5' está na pasta 'models/'")
        print("E que o arquivo de áudio de teste existe.")
    except Exception as e:
        print(f"Ocorreu um erro inesperado: {e}")