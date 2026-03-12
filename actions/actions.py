from typing import Any, Text, Dict, List, Optional
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet
import json, os, requests, random, time
from langdetect import detect

# ====== Hugging Face Chat API Setup ======
HF_TOKEN = "enter your api key here"   # replace if expired
HF_CHAT_API_URL = "https://router.huggingface.co/v1/chat/completions"
FASTAPI_URL = "http://localhost:8000/query"  # FastAPI should be running

# ====== Paths and KB ======
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TRUSTED_KB_PATH = os.path.join(BASE_DIR, "..", "fastapi_app", "trusted_kb.json")
with open(TRUSTED_KB_PATH, "r", encoding="utf-8") as f:
    TRUSTED_KB = json.load(f)

# ====== Fallback templates ======
fallback_templates = {
    "en": "I couldn't find an exact verified answer. Please consult your nearest clinic or call local health services.",
    "hi": "मुझे सत्यापित उत्तर नहीं मिला। कृपया अपने नज़दीकी क्लिनिक से संपर्क करें।",
    "or": "ନିଶ୍ଚିତ ଉତ୍ତର ମିଳିଲା ନାହିଁ। ଦୟାକରି ନିକଟତମ କ୍ଲିନିକ୍‌କୁ ସମ୍ପର୍କ କରନ୍ତୁ।",
}

# ====== Helper Functions ======
def detect_language_of_text(text: str) -> str:
    try:
        return detect(text)
    except:
        return "en"

def find_in_trusted_kb(query: str, lang="en") -> Optional[str]:
    q = query.lower()
    kb = TRUSTED_KB.get(lang, {})
    for key, answer in kb.items():
        if key.lower() in q:
            return answer
    # fallback: check all languages
    for lang_k, kb_map in TRUSTED_KB.items():
        for key, answer in kb_map.items():
            if key.lower() in q:
                return answer
    return None

def query_huggingface_chat(prompt: str, retries=2, delay=2) -> Optional[str]:
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    payload = {
        "model": "openai/gpt-oss-20b:nebius",  # replace with any accessible chat model
        "messages": [{"role": "user", "content": prompt}]
    }

    for attempt in range(retries + 1):
        try:
            response = requests.post(HF_CHAT_API_URL, headers=headers, json=payload, timeout=30)
            if response.status_code == 200:
                data = response.json()
                # Access assistant content
                if "choices" in data and len(data["choices"]) > 0:
                    message = data["choices"][0].get("message", {})
                    if "content" in message:
                        return message["content"].strip()
            else:
                print(f"[HF HTTP Error] Status: {response.status_code}, Text: {response.text}")
        except Exception as e:
            print(f"⚠️ HF API call failed on attempt {attempt + 1}: {e}")
            time.sleep(delay)
    return None

def llm_fallback(query: str, lang: str) -> Optional[str]:
    ans = find_in_trusted_kb(query, lang)
    if ans:
        print(f"[KB] Answer found: {ans}")
        return ans

    hf_ans = query_huggingface_chat(query)
    if hf_ans:
        print(f"[HF] Answer found: {hf_ans}")
        return hf_ans

    return None

# ====== Actions ======
class ActionDetectLanguage(Action):
    def name(self) -> Text:
        return "action_detect_language"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        last = tracker.latest_message.get('text') or ""
        lang = detect_language_of_text(last)
        lang_key = "hi" if lang.startswith("hi") else "or" if lang.startswith("or") else "en"
        return [SlotSet("user_language", lang_key)]

class ActionHandleQuery(Action):
    def name(self) -> Text:
        return "action_handle_query"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        user_text = tracker.latest_message.get('text') or ""
        lang = tracker.get_slot("user_language") or detect_language_of_text(user_text)
        lang_key = "hi" if lang.startswith("hi") else "or" if lang.startswith("or") else "en"

        # ====== 1. KB + HF fallback ======
        answer = llm_fallback(user_text, lang_key)

        # ====== 2. Disease-specific dynamic responses ======
        if not answer:
            disease_keywords = {
                "malaria": {
                    "en": "It seems like you are asking about malaria. Please consult a doctor immediately and take precautions like using mosquito nets.",
                    "hi": "ऐसा लगता है कि आप मलेरिया के बारे में पूछ रहे हैं। कृपया तुरंत डॉक्टर से परामर्श लें और मच्छरदानी का उपयोग करें।",
                    "or": "ମାଲେରିଆ ବିଷୟରେ ପ୍ରଶ୍ନ ଲାଗୁଛି। ଦୟାକରି ଡାକ୍ତରଙ୍କ ସହ ପରାମର୍ଶ କରନ୍ତୁ ଏବଂ ମଛମାଛ ନେଟ ବ୍ୟବହାର କରନ୍ତୁ।"
                },
            }
            for key, texts in disease_keywords.items():
                if key in user_text.lower():
                    answer = texts.get(lang_key, fallback_templates[lang_key])
                    print(f"[Disease] Matched '{key}', answer: {answer}")
                    break

        # ====== 3. Default fallback ======
        if not answer:
            answer = fallback_templates[lang_key]
            print(f"[Default] Using default fallback: {answer}")

        # Send response
        dispatcher.utter_message(text=answer, json_message={"lang": lang_key, "text": answer})

        # Save query to FastAPI
        try:
            requests.post(FASTAPI_URL, json={
                "text": user_text,
                "lang": lang_key,
                "user_id": tracker.sender_id,
                "answer": answer,
                "source": "kb" if answer in TRUSTED_KB.get(lang_key, {}).values() else "llm"
            }, timeout=5)
        except Exception as e:
            print(f"⚠️ Failed to log query to FastAPI: {e}")

        return [SlotSet("user_language", lang_key)]

class ActionDefaultFallback(Action):
    def name(self) -> Text:
        return "action_default_fallback"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        return ActionHandleQuery().run(dispatcher, tracker, domain)

class ActionSendSmsWhatsapp(Action):
    def name(self) -> Text:
        return "action_send_sms_whatsapp"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        user_text = tracker.latest_message.get('text') or ""
        dispatcher.utter_message(text=f"[Mock] Message sent via SMS/WhatsApp. Query: {user_text}")
        return []

class ActionVoiceTTS(Action):
    def name(self) -> Text:
        return "action_voice_tts"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        last = tracker.latest_message.get('text') or ""
        lang = tracker.get_slot("user_language") or "en"
        dispatcher.utter_message(json_message={"tts_request": {"text": last, "lang": lang}})
        return []

class ActionProactiveMonitor(Action):
    def name(self) -> Text:
        return "action_proactive_monitor"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        tips = [
            "Remember to wash your hands regularly and stay hydrated!",
            "Maintain social distancing and wear a mask in crowded areas.",
            "Ensure your vaccinations are up to date."
        ]
        dispatcher.utter_message(text=random.choice(tips))
        return []
