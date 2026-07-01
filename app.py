import os
from dotenv import load_dotenv
from azure.core.credentials import AzureKeyCredential
import azure.cognitiveservices.speech as speechsdk
import requests, uuid

load_dotenv()

AZURE_KEY = os.getenv("AZURE_KEY")
AZURE_REGION = os.getenv("AZURE_REGION")
AZURE_URL = os.getenv("AZURE_URL")

TTS_VOICES = {
    'ru': 'ru-RU-SvetlanaNeural',
    'uk': 'uk-UA-PolinaNeural',
    'en': 'en-US-JennyNeural',
    'fr': 'fr-FR-DeniseNeural',
}

LANG_CODES = {
    '1': 'ru',
    '2': 'uk',
    '3': 'en',
    '4': 'fr',
}

LANG_NAMES = {
    '1': 'RU', '2': 'UA', '3': 'EN', '4': 'FR'
}

STT_LANGS = {
    'ru': 'ru-RU',
    'uk': 'uk-UA',
    'en': 'en-US',
    'fr': 'fr-FR',
}

speech_config = speechsdk.SpeechConfig(
    subscription=AZURE_KEY,
    region=AZURE_REGION
)

translation_config = speechsdk.translation.SpeechTranslationConfig(
    subscription=AZURE_KEY,
    region=AZURE_REGION
)

def text_to_speech(text:str,language:str):
    if not text or not language:
        print("Текст или язык не указан")
        return

    voice = TTS_VOICES.get(language)

    if not voice:
        print(f"Голос для языка '{language}' не найден")
        return
    
    speech_config.speech_synthesis_voice_name = voice

    synthesier = speechsdk.SpeechSynthesizer(
        speech_config=speech_config
    )

    synthesier.speak_text(text)

def translate(text:str,from_lang:str,to_lang:str):
    if not text or not from_lang or not to_lang:
        return ""
    
    endpoint = "https://api.cognitive.microsofttranslator.com/translate"
    headers = {
        'Ocp-Apim-Subscription-Key': AZURE_KEY,
        'Ocp-Apim-Subscription-Region': AZURE_REGION,
        'Content-type': 'application/json',
        'X-ClientTraceId': str(uuid.uuid4())
    }

    params = {
        'api-version': '3.0',
        'from': from_lang,
        'to': to_lang
    }

    body = [{'text': text}]

    response = requests.post(endpoint,params=params, headers=headers, json=body)
    result = response.json()

    return result[0]['translations'][0]['text']

def speech_to_text(lang:str):
    stt = STT_LANGS.get(lang)

    if not stt:
        print(f"Язык '{lang}' не поддерживается для распознавания")
        return ''
    
    stt_config = speechsdk.SpeechConfig(
        subscription=AZURE_KEY,
        region=AZURE_REGION
    )
    stt_config.speech_recognition_language = stt

    audio_config = speechsdk.audio.AudioConfig(use_default_microphone=True)
    recognizer = speechsdk.SpeechRecognizer(
        speech_config=stt_config,
        audio_config=audio_config
    )

    print("Говорите... (ожидание)")
    result = recognizer.recognize_once()

    if result.reason == speechsdk.ResultReason.RecognizedSpeech:
        print(f"Распознано: {result.text}")
        return result.text
    elif result.reason == speechsdk.ResultReason.NoMatch:
        print("Речь не распознана")
        return ''
    
    return ''

def select_language(prompt: str) -> str:
    print(prompt)
    print("1. RU\n2. UA\n3. EN\n4. FR")
    choice = input("Введите выбор: ").strip()
    return LANG_CODES.get(choice, '')

from_lang = ""
to_lang = ""
text = ""
print("== Translator ==")
while(True):

    print("1. Выбрать с какого языка \n2. Выбрать на какой язык \n3. Ввести текст вручную \n4. Ввести текст голосом \n5.Выйти")
    print(f"[from: {from_lang or '?'} | to: {to_lang or '?'} | text: {text[:20] if text else '?'}]")
    choice = int(input("Введите параметр: "))
    
    match choice:
        case 1:
            from_lang = select_language("Выберите язык оригинала:")
        case 2:
            to_lang = select_language("Выберите язык перевода:")
        case 3:
            if not from_lang or not to_lang:
                print("Сначала выберите языки (пункты 1 и 2)")
                continue

            text = input("Введите текс: ").strip()
            
            try:
                translated_text = translate(text, from_lang, to_lang)
                print(f"\nПеревод: {translated_text}")
            except Exception as e:
                print(f"Ошибка перевода: {e}")
                continue

            while(True):
                print("1. Озвучить текст \n2. Озвучить перевод \n3. Назад")
                choice_speech =   int(input("Введите выбор: "))

                match choice_speech:
                    case 1:
                        text_to_speech(text, from_lang)
                    case 2:
                        text_to_speech(translated_text, to_lang)
                    case 3:
                        break
                    case _:
                        print("Неверный выбор")
        case 4:
            if not from_lang or not to_lang:
                print("Сначала выберите языки (пункты 1 и 2)")
                continue

            text = speech_to_text(from_lang)

            if not text:
                continue

            try:
                translated_text = translate(text, from_lang, to_lang)
                print(f"\nПеревод: {translated_text}")
            except Exception as e:
                print(f"Ошибка перевода: {e}")
                continue

            while(True):
                print("1. Озвучить текст \n2. Озвучить перевод \n3. Назад")
                choice_speech =   int(input("Введите выбор: "))

                match choice_speech:
                    case 1:
                        text_to_speech(text, from_lang)
                    case 2:
                        text_to_speech(translated_text, to_lang)
                    case 3:
                        break
                    case _:
                        print("Неверный выбор")

        
        case 5:
            print("Выход")
            break
        case _:
            print("Неверный выбор")

