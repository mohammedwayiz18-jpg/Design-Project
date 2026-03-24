from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from datetime import datetime
from textblob import TextBlob

app = Flask(__name__, template_folder="../templates", static_folder="../static")
app.secret_key = "mental_health_secret"

# ================= DATABASE =================

def get_db():
    conn = sqlite3.connect("users.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    db = get_db()
    db.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT)")
    db.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            text TEXT,
            emotion TEXT,
            date TEXT
        )
    """)
    db.commit()
    db.close()

# ================= MUSIC =================

MUSIC = {
    "calm": [
        "https://www.youtube.com/embed/5qap5aO4i9A",
        "https://www.youtube.com/embed/MIr3RsUWrdo"
    ],
    "motivation": [
        "https://www.youtube.com/embed/ZXsQAXx_ao0"
    ],
    "focus": [
        "https://www.youtube.com/embed/jfKfPfyJRdk"
    ],
    "happy": [
        "https://www.youtube.com/embed/ZbZSe6N_BXs"
    ]
}

# ================= INTELLIGENT ANALYSIS =================

def analyze_text(text):
    t = text.lower().strip()

    # ----------- STRONG CRISIS DETECTION -----------
    crisis_keywords = [
        "suicide",
        "kill myself",
        "i want to die",
        "want to die",
        "wanna die",
        "end my life",
        "no reason to live",
        "i hate my life",
        "self harm"
    ]

    for word in crisis_keywords:
        if word in t:
            return {
                "emotion": "Severe Crisis",
                "severity": "CRITICAL",
                "category": "Mental Health Emergency",
                "intensity": 100,
                "ai_summary": "Critical emotional distress detected. Immediate professional help is strongly recommended.",
                "do": [
                    "Contact emergency helpline immediately",
                    "Reach out to trusted person",
                    "Seek professional medical support"
                ],
                "dont": [
                    "Stay alone",
                    "Ignore these thoughts",
                    "Act impulsively"
                ],
                "songs": MUSIC["calm"]
            }

    # ----------- HEALTH ANXIETY -----------
    if "heart attack" in t or "chest pain" in t:
        return {
            "emotion": "Health Anxiety",
            "severity": "HIGH",
            "category": "Medical Concern",
            "intensity": 85,
            "ai_summary": "Health-related fear detected. Consult a medical professional instead of self-diagnosing.",
            "do": [
                "Consult a doctor immediately",
                "Practice slow breathing",
                "Stay calm"
            ],
            "dont": [
                "Panic excessively",
                "Ignore real symptoms"
            ],
            "songs": MUSIC["calm"]
        }

    # ----------- RELATIONSHIP DISTRESS -----------
    if any(word in t for word in ["breakup", "relationship", "heartbroken"]):
        return {
            "emotion": "Relationship Distress",
            "severity": "HIGH",
            "category": "Emotional Pain",
            "intensity": 75,
            "ai_summary": "Relationship-related emotional pain detected. Healing takes time and support.",
            "do": [
                "Give yourself emotional space",
                "Talk to close friends",
                "Focus on self-care"
            ],
            "dont": [
                "Blame yourself completely",
                "Make emotional decisions"
            ],
            "songs": MUSIC["calm"]
        }

    # ----------- CAREER / EXAM STRESS -----------
    if any(word in t for word in ["exam", "job", "career", "interview", "marks"]):
        return {
            "emotion": "Performance Stress",
            "severity": "MEDIUM",
            "category": "Career / Academic",
            "intensity": 70,
            "ai_summary": "Performance-related stress detected. Structured preparation reduces anxiety.",
            "do": [
                "Create structured plan",
                "Take scheduled breaks",
                "Improve step-by-step"
            ],
            "dont": [
                "Compare with others excessively",
                "Give up quickly"
            ],
            "songs": MUSIC["focus"]
        }

    # ----------- ANGER -----------
    if any(word in t for word in ["angry", "hate", "frustrated", "rage"]):
        return {
            "emotion": "Anger",
            "severity": "MEDIUM",
            "category": "Emotional Reactivity",
            "intensity": 65,
            "ai_summary": "Anger detected. Delayed response and calm thinking reduce conflict.",
            "do": [
                "Take deep breaths",
                "Step away from situation",
                "Respond later calmly"
            ],
            "dont": [
                "React immediately",
                "Send impulsive messages"
            ],
            "songs": MUSIC["calm"]
        }

    # ----------- SENTIMENT FALLBACK -----------
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity

    if polarity < -0.4:
        return {
            "emotion": "High Emotional Distress",
            "severity": "HIGH",
            "category": "Negative Mood",
            "intensity": 80,
            "ai_summary": "Strong negative emotional tone detected.",
            "do": [
                "Talk to someone you trust",
                "Take a short walk",
                "Engage in calming activity"
            ],
            "dont": [
                "Overthink continuously"
            ],
            "songs": MUSIC["calm"]
        }

    if polarity < 0:
        return {
            "emotion": "Low Mood",
            "severity": "MEDIUM",
            "category": "Mild Emotional Stress",
            "intensity": 60,
            "ai_summary": "Mild emotional imbalance detected.",
            "do": [
                "Listen to uplifting music",
                "Stay physically active"
            ],
            "dont": [
                "Ignore emotions"
            ],
            "songs": MUSIC["motivation"]
        }

    if polarity > 0:
        return {
            "emotion": "Positive Mood",
            "severity": "LOW",
            "category": "Stable Emotion",
            "intensity": 35,
            "ai_summary": "Positive emotional tone detected.",
            "do": [
                "Maintain healthy habits",
                "Share positivity"
            ],
            "dont": [
                "Overcommit yourself"
            ],
            "songs": MUSIC["happy"]
        }

    return {
        "emotion": "Neutral",
        "severity": "LOW",
        "category": "Balanced State",
        "intensity": 50,
        "ai_summary": "Neutral emotional tone detected.",
        "do": [
            "Maintain daily balance"
        ],
        "dont": [
            "Overwork excessively"
        ],
        "songs": MUSIC["focus"]
    }

# ================= ROUTES =================

@app.route("/", methods=["GET","POST"])
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        db=get_db()
        user=db.execute("SELECT * FROM users WHERE username=? AND password=?",
                        (request.form["username"],request.form["password"])).fetchone()
        db.close()
        if user:
            session["username"]=user["username"]
            return redirect(url_for("dashboard"))
        return render_template("login.html",error="Invalid credentials")
    return render_template("login.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method=="POST":
        db=get_db()
        try:
            db.execute("INSERT INTO users VALUES (?,?)",
                       (request.form["username"],request.form["password"]))
            db.commit()
            db.close()
            return redirect(url_for("login"))
        except:
            db.close()
            return render_template("register.html",error="Username exists")
    return render_template("register.html")

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))

    result = None
    db = get_db()

    if request.method == "POST":
        text = request.form["text"]
        result = analyze_text(text)

        db.execute(
            "INSERT INTO history (username, text, emotion, date) VALUES (?, ?, ?, ?)",
            (
                session["username"],
                text,
                result["emotion"],
                datetime.now().strftime("%d-%m-%Y %H:%M")
            )
        )
        db.commit()

    # -------- FETCH HISTORY FOR GRAPH --------
    history_rows = db.execute(
        "SELECT emotion, date FROM history WHERE username=? ORDER BY id ASC",
        (session["username"],)
    ).fetchall()

    db.close()

    # Convert emotions to score for graph
    emotion_map = {
        "Severe Crisis": 100,
        "Critical Risk": 100,
        "High Emotional Distress": 80,
        "Performance Stress": 70,
        "Relationship Distress": 75,
        "Health Anxiety": 85,
        "Low Mood": 60,
        "Anger": 65,
        "Positive Mood": 30,
        "Positive State": 30,
        "Neutral": 50
    }

    chart_labels = []
    chart_values = []

    for row in history_rows:
        chart_labels.append(row["date"])
        chart_values.append(emotion_map.get(row["emotion"], 50))

    return render_template(
        "dashboard.html",
        result=result,
        chart_labels=chart_labels,
        chart_values=chart_values
    )


@app.route("/history")
def history():
    if "username" not in session:
        return redirect(url_for("login"))
    db=get_db()
    rows=db.execute("SELECT * FROM history WHERE username=? ORDER BY id DESC",
                    (session["username"],)).fetchall()
    db.close()
    return render_template("history.html",history=rows)

@app.route("/profile", methods=["GET", "POST"])
def profile():
    if "username" not in session:
        return redirect(url_for("login"))

    db = get_db()

    if request.method == "POST":
        new_username = request.form["username"]

        try:
            db.execute(
                "UPDATE users SET username=? WHERE username=?",
                (new_username, session["username"])
            )
            db.commit()
            session["username"] = new_username
        except:
            pass

    db.close()
    return render_template("profile.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__=="__main__":
    init_db()
    app.run(debug=True)
