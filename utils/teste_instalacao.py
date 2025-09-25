#from playsound import playsound
#playsound('n3.mp3')
import pygame
pygame.mixer.init()
pygame.mixer.music.load("n3.mp3")
pygame.mixer.music.play()
while pygame.mixer.music.get_busy():
    continue

#import speech_recognition
#print('Speech Recognition: ', speech_recognition.__version__)

#import pyttsx3
#pyttsx3.speak('Testando a biblioteca')

import tensorflow
print('TensorFlow: ', tensorflow.__version__)

import librosa
print('Librosa:', librosa.__version__)

import matplotlib
print('Matplotlib: ', matplotlib._get_version())
import seaborn
print('Seaborn: ', seaborn.__version__)

import pyaudio
print('Pyaudio ok!')