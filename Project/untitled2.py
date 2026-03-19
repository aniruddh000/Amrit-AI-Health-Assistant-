import random
import json
import pickle
import os
import queue, threading, pyttsx3
import nltk
from nltk.stem import WordNetLemmatizer
from tensorflow.keras.models import load_model

import numpy as np
import speech_recognition as sr
import pyttsx3
import time

lemmatizer = WordNetLemmatizer()
for _res in ('punkt', 'punkt_tab', 'wordnet'):
  try:
    nltk.download(_res)
  except Exception as _e:
    print(f"Warning: couldn't download NLTK resource {_res}: {_e}")

INTENT_PATH = os.path.join(os.path.dirname(__file__), 'intent.json')
if os.path.exists(INTENT_PATH):
  try:
    with open(INTENT_PATH, 'r', encoding='utf-8') as _f:
      intents = json.load(_f)
  except Exception as _e:
    print(f"Error: failed to parse intents JSON at {INTENT_PATH}: {_e}")
    intents = {"intents": []}
else:
  print(f"Warning: intent file not found at {INTENT_PATH}. Using empty intents.")
  intents = {"intents": []}
words=pickle.load(open('words.pkl','rb'))
classes=pickle.load(open('classes.pkl','rb'))
model=load_model('chatbot_model (1).h5')

def clean_up__sentence(sentence):
  sentence_words=nltk.word_tokenize(sentence)
  sentence_words=[lemmatizer.lemmatize(word) for word in sentence_words]
  return sentence_words
def bag_of_words(sentence):
  sentence_words=clean_up__sentence(sentence)
  bag=[0]*len(words)
  for w in sentence_words:
    for i,word in enumerate(words):
      if word==w:
        bag[i]=1
  return np.array(bag)
def predict_class(sentence):
  bow=bag_of_words(sentence)
  res=model.predict(np.array([bow]))[0]
  ERROR_THRESHOLD=0.25
  result=[[i,r] for i,r in enumerate(res) if r>ERROR_THRESHOLD]
  result.sort(key=lambda x:x[1],reverse=True)
  return_list=[]
  for r in result:
    return_list.append({'intent':classes[r[0]],'probability':str(r[1])})
  return return_list

def get_response(intents_list,intents_json):
  tag=intents_list[0]['intent']
  list_of_intents=intents_json['intents']
  for i in list_of_intents:
    if i['tag']==tag:
      result=random.choice(i['responses'])
      break
  return result

def calling_the_bot(txt):
  global res
  predict=predict_class(txt)
  res=get_response(predict,intents)
  # Check if engine is initialized before using say and runAndWait
  if 'engine' in globals() and engine:
    # engine.say expects a single string argument — combine response into one string
    engine.say("FOUND IT. FROM OUR DATABASE we found that : " + str(res))
    engine.runAndWait()
  print("Your Symptom was : ",txt)
  print("Result found out is :",res)



# Initialize one shared TTS engine
engine = pyttsx3.init()
engine.setProperty('rate', 200)
engine.setProperty('volume', 1.0)
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)  # Default: female voice

# Thread-safe queue for text-to-speech
speech_queue = queue.Queue()

def tts_worker():
    while True:
        text = speech_queue.get()
        if text is None:   # Graceful shutdown signal
            break
        try:
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print("TTS Error:", e)
        finally:
            speech_queue.task_done()

# Start background thread once
tts_thread = threading.Thread(target=tts_worker, daemon=True)
tts_thread.start()

def speak(text: str):
    """Thread-safe speech function"""
    speech_queue.put(str(text))




  


if __name__=='__main__':
  print('Bot is running')
  recognizer=sr.Recognizer()
  engine = None  # Initialize engine to None
  try:
    # Initialize pyttsx3 using the platform default driver. On Windows the
    # default will normally be 'sapi5'. Avoid forcing 'espeak' (Linux) which
    # will fail on Windows. Fall back to 'sapi5' if the default fails.
    try:
      engine = pyttsx3.init()
    except Exception:
      engine = pyttsx3.init('sapi5')
    rate=engine.getProperty('rate')
    engine.setProperty('rate',200)
    volume=engine.getProperty('volume')
    engine.setProperty('volume',1.0)
    voices=engine.getProperty('voices')
    engine.say( "Hello boss, I am friday, your personal Talking Healthcare Chatbot.")
    # engine.runAndWait()
    engine.say("IF YOU WANT TO CONTINUE WITH MALE VOICE PLEASE SAY MALE. OTHERWISE SAY FEMALE.")
    engine.runAndWait()

    with sr.Microphone() as source:
      recognizer.adjust_for_ambient_noise(source,duration=.2)
      audio=recognizer.listen(source)
      audio=recognizer.recognize_google(audio)
      if voices and len(voices) > 1 and audio=="Female".lower():
        engine.setProperty('voice',voices[0].id)
        print("Female Voice Selected")
      elif voices and len(voices) > 1:
        engine.setProperty('voice',voices[1].id)
        print("Male Voice Selected")
      else:
        print("Using default voice.")
  except Exception as e:
    print(f"Error initializing pyttsx3: {e}")
    print("Text-to-speech functionality will be disabled.")

  while True:
    with sr.Microphone() as symptom:
        speak("Say your symptoms, I am listening.")
        try:
            recognizer.adjust_for_ambient_noise(symptom, duration=0.2)
            symp = recognizer.listen(symptom)
            text = recognizer.recognize_google(symp)
            time.sleep(0.3)

            speak(f"You said {text}")
            speak("Analyzing your symptoms, please wait.")
            time.sleep(1)

            calling_the_bot(text)

        except sr.UnknownValueError:
            speak("Sorry, either your symptom is unclear to me or it is not present in our database. Please try again.")
            print("Sorry, either your symptom is unclear to me or it is not present in our database. Please try again.")

        # Ask user if they want to continue
        finally:
            speak("If you want to continue, please say True. Otherwise, say False.")
            print("If you want to continue, please say True. Otherwise, say False.")

    with sr.Microphone() as ans:
        recognizer.adjust_for_ambient_noise(ans, duration=0.2)
        voice = recognizer.listen(ans)
        final = recognizer.recognize_google(voice)
        final = final.lower().strip()

    if final in ['false', 'no', 'exit', 'please exit', 'stop']:
      speak("Thank you. Shutting down now.")
      print("Bot has been stopped by the user.")
    # Gracefully close the TTS system
      speech_queue.put(None)
      tts_thread.join(timeout=2)
      engine.stop()
      exit(0)



