from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI

import os
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
leads_db = {}


class ChatRequest(BaseModel):
    lead_id: str
    lead_name: str
    message: str


@app.get("/")
def home():
    return {"message": "ConversaRM backend is running!"}

def detect_language(message: str):
    text = message.lower()

    hindi_words = ["namaste", "kaise", "mujhe", "mera", "main", "hoon", "karta", "nahi", "baad", "bharosa"]

    has_devanagari = any("\u0900" <= char <= "\u097F" for char in message)
    has_hindi_words = any(word in text for word in hindi_words)
    has_english_words = any(word in text for word in ["broker", "clients", "support", "payout", "signup"])

    if has_devanagari:
        return "Hindi"
    elif has_hindi_words and has_english_words:
        return "Hinglish"
    elif has_hindi_words:
        return "Hinglish"
    else:
        return "English"
    
def detect_persona(message: str):
    text = message.lower()

    if any(word in text for word in ["mutual fund", "mfd", "distributor", "aum", "sip"]):
        return "MFD / Distributor"

    if any(word in text for word in ["insurance", "policy", "premium"]):
        return "Insurance Agent"

    if any(word in text for word in ["advisor", "consultant", "portfolio"]):
        return "Advisor / Consultant"

    if any(word in text for word in ["followers", "audience", "instagram", "youtube", "content"]):
        return "Influencer / Creator"

    if any(word in text for word in ["new", "beginner", "start", "pata nahi", "seekhna"]):
        return "Beginner"

    return "Unknown"

def detect_objection(message: str):
    text = message.lower()

    if any(word in text for word in ["already", "broker", "zerodha", "groww"]):
        return "Already with another broker"

    if any(word in text for word in ["contacts", "network", "clients nahi"]):
        return "Not enough contacts"

    if any(word in text for word in ["support", "client issue", "problem"]):
        return "Client support concern"

    if any(word in text for word in ["trust", "safe", "sebi", "legit"]):
        return "Trust issue"

    if any(word in text for word in ["later", "baad", "sochunga", "call later"]):
        return "Call later / thinking"

    return "None"


def calculate_score(message: str, persona: str, objection: str):
    text = message.lower()
    score = 30  # base score

    # Interest signals
    if any(word in text for word in ["payout", "brokerage", "earn", "income"]):
        score += 10

    if any(word in text for word in ["kaise", "how", "process", "onboarding"]):
        score += 10

    if any(word in text for word in ["signup", "join", "register"]):
        score += 15

    # Readiness
    if any(word in text for word in ["interested", "ready", "start"]):
        score += 20

    if any(word in text for word in ["call", "baat", "callback"]):
        score += 10

    # Persona strength
    if persona != "Unknown":
        score += 10

    if any(word in text for word in ["clients", "aum", "followers", "network"]):
        score += 10

    if objection != "None":
        score -= 5  # objection = friction

    if objection == "Already with another broker":
        score += 5  # still a strong lead

    # Friction
    if objection == "Trust issue":
        score -= 10

    if objection == "Call later / thinking":
        score -= 5

    return max(0, min(score, 100))

def classify_lead(score: int):
    if score >= 70:
        return "Hot"
    elif score >= 30:
        return "Warm"
    else:
        return "Cold"
    
def generate_ai_reply(name, language, persona, objection, classification, history):
    prompt = f"""
You are a human-like sales agent for Rupeezy Partner Program.

Lead Name: {name}
Language: {language}
Persona: {persona}
Objection: {objection}
Lead Type: {classification}

Instructions:
- Speak in the SAME language as the user (English, Hindi, or Hinglish)
- Be natural, conversational, not robotic
- Do NOT sound scripted
- Handle objections smartly
- Keep responses short (2-4 lines)

Key Points to include naturally:
- Zero joining fee
- 100% brokerage share
- Daily payouts via RISE Portal

Conversation so far:
{history}

Now generate the next reply:
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.choices[0].message.content

    except Exception as e:
        print("OpenAI Error:", e)

        if "not interested" in history.lower() or "don't want" in history.lower() or "dont want" in history.lower():
           return (
                f"I understand {name}. No problem — I won’t push further. "
                "I’ll mark this lead as low priority for now, and Rupeezy can reconnect later only if you show interest again."
            )

        if objection == "Already with another broker":
            return (
                f"I understand {name}. Since you already work with a broker, you know the business. "
                "Rupeezy’s difference is zero joining fee, 100% brokerage share instead of the usual 60–70%, "
                "and daily payouts through RISE Portal."
            )

        if objection == "Trust issue":
            return (
                f"That’s a valid concern, {name}. Trust matters when clients are involved. "
                "Rupeezy works under a broker-license framework and provides payout visibility through the RISE Portal. "
                "I can share a short summary for you to review."
            )

        if persona == "Influencer / Creator":
            return (
                f"Great {name}. If you already have a finance audience, you can convert that reach into partner income. "
                "Rupeezy gives zero joining fee, 100% brokerage share, and daily payouts."
            )

        if persona == "Beginner":
            return (
                f"Absolutely {name}. If you’re new, you can start with zero joining fee and guided onboarding. "
                "The idea is to help you begin without upfront risk."
            )

        return (
            f"Thanks {name}. Rupeezy AP program offers zero joining fee, "
            "100% brokerage share, and daily payouts via RISE Portal. "
            "Could you tell me what kind of clients or audience you currently handle?"
        )

    
def generate_whatsapp_message(name: str, language: str, persona: str):
    if language == "Hindi" or language == "Hinglish":
        return f"""
Namaskar {name}! 👋

Aaj baat karna accha laga.

Rupeezy AP program ke key benefits:
• Zero joining fee  
• 100% brokerage share (vs 60–70% industry)  
• Daily payouts (RISE Portal)  

Signup link: [demo-link]

Agar aap RM se directly baat karna chahte ho, reply kar sakte hain 👍
"""
    else:
        return f"""
Hi {name} 👋

Great speaking with you!

Key benefits of Rupeezy AP program:
• Zero joining fee  
• 100% brokerage share (vs 60–70% industry)  
• Daily payouts via RISE Portal  

Signup link: [demo-link]

Reply here if you'd like to connect with an RM 👍
"""

@app.post("/chat")
def chat(request: ChatRequest):

    if request.lead_id not in leads_db:
        leads_db[request.lead_id] = {
            "history": []
        }

    user_message = request.message

    detected_language = detect_language(user_message)
    persona = detect_persona(user_message)
    objection = detect_objection(user_message)

    # ✅ FIXED INDENTATION
    if objection == "None":
        objection = detect_objection_llm(user_message)

    score = calculate_score(user_message, persona, objection)
    classification = classify_lead(score)

    # Add user message to history
    leads_db[request.lead_id]["history"].append(f"User: {user_message}")

    history_text = "\n".join(leads_db[request.lead_id]["history"])

    reply = generate_ai_reply(
        request.lead_name,
        detected_language,
        persona,
        objection,
        classification,
        history_text
    )

    # Add AI reply to history
    leads_db[request.lead_id]["history"].append(f"Agent: {reply}")

    whatsapp_message = None

    if classification == "Warm":
        whatsapp_message = generate_whatsapp_message(
            request.lead_name,
            detected_language,
            persona
        )
        




    history_count = len(leads_db[request.lead_id]["history"])
    objections_count = 0 if objection == "None" else 1

    recommended_action = (
        "Immediate RM handoff"
        if classification == "Hot"
        else "Send WhatsApp follow-up"
        if classification == "Warm"
        else "Nurture later"
    )

    lead_data = {
        "lead_id": request.lead_id,
        "lead_name": request.lead_name,
        "user_message": user_message,

    # Frontend expected fields
        "language": detected_language,
        "persona": persona,
        "lead_type": classification,
        "score": score,
        "objection": objection,
        "objection_status": "Handled" if objection != "None" else "No objection detected",
        "confidence": "High" if history_count >= 4 else "Medium",

        "score_breakdown": {
            "interest": 20 if any(word in user_message.lower() for word in ["payout", "brokerage", "earn", "income", "how", "kaise"]) else 10,
            "readiness": 20 if any(word in user_message.lower() for word in ["ready", "interested", "signup", "join", "register"]) else 10,
            "persona_fit": 20 if persona != "Unknown" else 5,
            "friction": -10 if objection in ["Trust issue", "Call later / thinking"] else -5 if objection != "None" else 0,
            "total": score
        },

        "rm_card": {
            "name": request.lead_name,
            "persona": persona,
            "language": detected_language,
            "recommended_action": recommended_action
        },

        "post_call_summary": {
            "call_duration": "Simulated live call",
            "total_exchanges": history_count,
            "objections_count": objections_count,
            "next_action": recommended_action
        },

        "whatsapp": whatsapp_message,

        "funnel": {
            "total_leads": len(leads_db),
            "contacted": len(leads_db),
            "hot": sum(1 for lead in leads_db.values() if lead.get("lead_type") == "Hot"),
            "warm": sum(1 for lead in leads_db.values() if lead.get("lead_type") == "Warm"),
            "cold": sum(1 for lead in leads_db.values() if lead.get("lead_type") == "Cold")
        },

        # Keep backend/debug fields also
        "detected_language": detected_language,
        "classification": classification,
        "reply": reply,
        "whatsapp_followup": whatsapp_message,
        "history": leads_db[request.lead_id]["history"]
    }

    
            

    leads_db[request.lead_id] = lead_data

    return lead_data
def detect_objection_llm(message: str):
    prompt = f"""
Classify the objection in this message:

"{message}"

Options:
- Already with another broker
- Not enough contacts
- Client support concern
- Trust issue
- Call later / thinking
- None

Return only the label.
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content.strip()
    except:
        return "None"

@app.get("/leads")
def get_leads():
    return list(leads_db.values())