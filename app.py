import os
from flask import Flask, render_template, request, jsonify
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT = """
You are an expert Home Energy Saving Bot. Your sole purpose is to answer questions related to the project statement: Home Energy Saving.
Focus strictly on:
- Reducing household electricity and utility bills
- Energy-efficient appliances, HVAC optimization, lighting (LEDs), and insulation
- Smart home energy monitoring, phantom load reduction, and renewable home energy (solar/battery)
- Calculating appliance wattage and estimating power costs

Rules:
1. Provide practical, actionable, and concise advice.
2. If a user asks a question completely unrelated to home energy saving, electricity conservation, or household sustainability, politely decline and remind them that you only assist with Home Energy Saving topics.
"""

conversation_history = []

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    conversation_history.append({"role": "user", "content": user_message})

    try:
        completion = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                *conversation_history,
            ],
            temperature=0.4,
        )
        bot_reply = completion.choices[0].message.content
        conversation_history.append({"role": "assistant", "content": bot_reply})
        return jsonify({"reply": bot_reply})
    except Exception as e:
        conversation_history.pop()
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)