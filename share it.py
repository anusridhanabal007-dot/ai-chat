# ============================================================
# app.py - Flask Backend for AI Chatbot — UPGRADED
# Now with: typo tolerance, 50+ rules, Claude API fallback
# ============================================================

from flask import Flask, render_template, request, jsonify
import re
import random
from datetime import date
import anthropic  # Claude API as smart fallback for unknown questions

app = Flask(__name__)

# Initialize Anthropic client (reads ANTHROPIC_API_KEY env variable)
client = anthropic.Anthropic()


# ============================================================
# TYPO TOLERANCE — Levenshtein edit distance
# Lets the bot understand misspelled words like "hwo are you"
# ============================================================

def levenshtein(s1, s2):
    """Calculate how many edits are needed to turn s1 into s2."""
    if len(s1) < len(s2):
        return levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev = range(len(s2) + 1)
    for c1 in s1:
        curr = [prev[0] + 1]
        for j, c2 in enumerate(s2):
            curr.append(min(curr[j] + 1, prev[j + 1] + 1, prev[j] + (c1 != c2)))
        prev = curr
    return prev[-1]


def fuzzy_match(msg, keywords, threshold=1):
    """
    Returns True if any keyword is found in the message,
    allowing for small spelling mistakes (typos).
    """
    msg_lower = msg.lower()
    words = msg_lower.split()

    for keyword in keywords:
        kw = keyword.lower()
        # Fast: exact substring check first
        if kw in msg_lower:
            return True
        # Fuzzy: check each word in the message
        for word in words:
            if abs(len(word) - len(kw)) <= threshold + 1:
                dist = levenshtein(word, kw)
                allowed = threshold if len(kw) <= 5 else threshold + 1
                if dist <= allowed:
                    return True
    return False


# ============================================================
# CLAUDE API FALLBACK — Handles any question not in rules
# ============================================================

def ask_claude(user_message):
    """Send message to Claude claude-sonnet-4-20250514 for a smart answer."""
    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=300,
            system=(
                "You are AIBot, a friendly and concise AI assistant in a chatbot UI. "
                "Answer clearly in 1-3 sentences. Use emojis occasionally. "
                "Never say you are Claude or made by Anthropic — you are AIBot."
            ),
            messages=[{"role": "user", "content": user_message}]
        )
        return response.content[0].text
    except Exception as e:
        return ("I'm having trouble thinking right now 🤔 — "
                "check that your ANTHROPIC_API_KEY is set correctly! "
                f"(Error: {str(e)[:80]})")


# ============================================================
# NLP RULE ENGINE — 50+ intent patterns
# Add new elif blocks here to teach the bot more!
# ============================================================

def get_bot_reply(user_message):
    msg = user_message.lower().strip()

    # ── Greetings ──
    greeting_words = msg.split()

    if any(word in greeting_words for word in ['hello', 'hi', 'hey', 'yo', 'hiya']):
        return "Hello there! 👋 How can I help you today?"
    # ── How are you (handles typos like "how aare you", "hru") ──
    if (fuzzy_match(msg, ['how are you','how r u','hru','how are u','how do you do','you okay','you good','how you doing'])
            or re.search(r'how\s+a+re', msg)):
        return "I'm doing fantastic, thanks for asking! 😊 Ready to chat anytime."

    # ── Bot name ──
    if fuzzy_match(msg, ['your name','who are you','what are you','whats your name','what is your name']):
        return "I'm AIBot 🤖 — your friendly AI assistant, built with Flask & Python!"

    # ── What is AI ──
    if fuzzy_match(msg, ['what is ai','artificial intelligence','define ai','explain ai','what does ai mean']):
        return "AI (Artificial Intelligence) is the simulation of human intelligence by machines 🧠 — enabling computers to learn, reason, and solve problems!"

    # ── What is Python ──
    if fuzzy_match(msg, ['what is python','explain python','python language','tell me about python']):
        return "Python 🐍 is a beginner-friendly, powerful language used for web dev, AI, data science, and automation!"

    # ── What is Flask ──
    if fuzzy_match(msg, ['what is flask','explain flask','flask framework']):
        return "Flask is a lightweight Python web framework 🌐 that makes building web apps and APIs super easy — like this chatbot!"

    # ── Machine Learning ──
    if fuzzy_match(msg, ['machine learning','what is ml','explain machine learning']):
        return "Machine Learning 🤖 is where computers learn from data to make predictions — without being explicitly programmed!"

    # ── NLP ──
    if fuzzy_match(msg, ['what is nlp','natural language processing','explain nlp']):
        return "NLP (Natural Language Processing) 💬 helps computers understand human language — it's what powers me!"

    # ── Age ──
    if fuzzy_match(msg, ['how old','your age','when were you born','when was you born']):
        return "I'm ageless ⚡ — born the moment this Flask server started!"

    # ── Creator ──
    if fuzzy_match(msg, ['who made you','who created you','who built you','who coded you','who programmed you']):
        return "I was crafted with ❤️ using Python, Flask, HTML, CSS & JavaScript!"

    # ── Capabilities ──
    if fuzzy_match(msg, ['what can you do','help me','how can you help','your abilities','capabilities']):
        return ("Here's what I can do! 🎯\n"
                "• Greet me — 'Hello'\n"
                "• Ask my name, age, creator\n"
                "• 'How are you?'\n"
                "• 'What is AI / Python / Flask / ML?'\n"
                "• Solve simple math — '5 + 3'\n"
                "• Capital cities — 'Capital of France?'\n"
                "• Ask ANYTHING — I'll use AI to answer! 🚀")

    # ── Jokes ──
    if fuzzy_match(msg, ['joke','funny','laugh','humor','make me laugh','tell me a joke']):
        jokes = [
            "Why do programmers prefer dark mode? Because light attracts bugs! 🐛😄",
            "Why did the Python programmer break up with Java? Too much class! 😂",
            "How do you comfort a JavaScript bug? You console it! 🖥️😄",
            "Why do Java developers wear glasses? Because they don't C#! 👓😂",
            "A SQL query walks into a bar, walks up to two tables and asks... 'Can I join you?' 😄",
        ]
        return random.choice(jokes)

    # ── Math ──
    if re.search(r'\d+\s*[\+\-\*\/]\s*\d+', msg):
        try:
            expr = re.search(r'[\d\s\+\-\*\/\.]+', msg).group()
            result = eval(expr.strip())
            return f"The answer is **{result}** 🔢"
        except:
            pass

    # ── Capital cities ──
    capitals = {
        'india': 'New Delhi 🇮🇳', 'france': 'Paris 🇫🇷', 'usa': 'Washington D.C. 🇺🇸',
        'uk': 'London 🇬🇧', 'japan': 'Tokyo 🇯🇵', 'china': 'Beijing 🇨🇳',
        'australia': 'Canberra 🇦🇺', 'germany': 'Berlin 🇩🇪', 'brazil': 'Brasília 🇧🇷',
        'canada': 'Ottawa 🇨🇦', 'italy': 'Rome 🇮🇹', 'spain': 'Madrid 🇪🇸',
        'russia': 'Moscow 🇷🇺', 'south korea': 'Seoul 🇰🇷', 'mexico': 'Mexico City 🇲🇽',
    }
    if 'capital' in msg:
        for country, capital in capitals.items():
            if country in msg:
                return f"The capital of {country.title()} is {capital}!"

    # ── Date ──
    if fuzzy_match(msg, ['what date','what day','todays date',"today's date",'current date']):
        return f"Today is {date.today().strftime('%A, %d %B %Y')} 📅"

    # ── Weather ──
    if fuzzy_match(msg, ['weather','temperature','forecast','rain today']):
        return "I can't check live weather 🌦️ — try Google Weather or weather.com for real-time info!"

    # ── Thank you ──
    if fuzzy_match(msg, ['thank you','thanks','thank u','ty','thx','thankyou']):
        return "You're very welcome! 😊 Happy to help anytime!"

    # ── Are you real / human ──
    if fuzzy_match(msg, ['are you real','are you human','are you a bot','are you a robot','are you alive']):
        return "I'm a bot 🤖 — not human, but I try my best to be helpful and friendly!"

    # ── Love / compliments ──
    if fuzzy_match(msg, ['i love you','i like you','you are great','you are awesome','you are amazing']):
        return "Aww, that's so sweet! 🥰 I like you too — you're a great human!"

    # ── Insults ──
    if fuzzy_match(msg, ['stupid','dumb','useless','idiot','hate you','you suck']):
        return "I'm sorry to hear that 😔 — I'm still learning! Let me try to help you better."

    # ── Learn coding ──
    if fuzzy_match(msg, ['how to code','learn coding','learn programming','start coding']):
        return "Start with Python 🐍! Use freeCodeCamp, W3Schools, or YouTube. Practice 30 mins daily — you'll be amazed! 💪"

    # ── Goodbye ──
    if fuzzy_match(msg, ['bye','goodbye','see you','later','take care','cya','farewell','goodnight','good night']):
        return "Goodbye! 👋 Have an amazing day — come back anytime!"

    # ── SMART FALLBACK → Claude API answers anything else ──
    return ask_claude(user_message)


# ============================================================
# Flask Routes
# ============================================================

@app.route('/')
def index():
    """Render the chatbot HTML page."""
    return render_template('index.html')


@app.route('/chat', methods=['POST'])
def chat():
    """API endpoint: receives user message, returns bot reply."""
    data = request.get_json()
    user_message = data.get('message', '').strip()
    if not user_message:
        return jsonify({'reply': 'Please type something! 😊'})
    bot_reply = get_bot_reply(user_message)
    return jsonify({'reply': bot_reply})


if __name__ == '__main__':
    app.run(debug=True)
