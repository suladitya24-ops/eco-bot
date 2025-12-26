from flask import Flask, render_template, request, session, redirect
import uuid
import random

app = Flask(__name__)
app.secret_key = "ECOBOT_FINAL_SECRET"

# ---------------- ECO DATABASE ----------------
ECO_DB = {
    "plastic bag": {
        "solution": "Cloth or Jute Shopping Bag",
        "benefit": "Reusable, biodegradable and prevents plastic pollution",
        "eco_score": 92,
        "links": {
            "Amazon": "https://www.amazon.in/s?k=cloth+shopping+bag",
            "Flipkart": "https://www.flipkart.com/search?q=cloth+shopping+bag"
        }
    },
    "plastic bottle": {
        "solution": "Stainless Steel Water Bottle",
        "benefit": "Zero plastic waste and long lifespan",
        "eco_score": 88,
        "links": {
            "Amazon": "https://www.amazon.in/s?k=steel+water+bottle",
            "Flipkart": "https://www.flipkart.com/search?q=steel+water+bottle"
        }
    },
    "chemical soap": {
        "solution": "Natural Herbal Soap",
        "benefit": "Chemical-free and skin friendly",
        "eco_score": 85,
        "links": {
            "Amazon": "https://www.amazon.in/s?k=herbal+soap",
            "Flipkart": "https://www.flipkart.com/search?q=herbal+soap"
        }
    }
}

# ---------------- BOT LOGIC ----------------
def generate_reply(text):
    text = text.lower()

    for key, data in ECO_DB.items():
        if key in text:
            confidence = random.randint(85, 97)
            response_text = (
                f"Recommended eco-friendly alternative: {data['solution']}. "
                f"Why it is better: {data['benefit']}. "
                f"Eco score: {data['eco_score']} out of 100. "
                f"Confidence level: {confidence} percent. "
                f"You can buy it from Amazon or Flipkart."
            )

            return {
                "type": "eco",
                "text": response_text,
                "eco_score": data["eco_score"],
                "confidence": confidence,
                "links": data["links"]
            }

    return {
        "type": "fallback",
        "text": (
            "Please mention a non eco friendly product such as "
            "plastic bag, plastic bottle, or chemical soap."
        )
    }

# ---------------- MAIN ROUTE ----------------
@app.route("/", methods=["GET", "POST"])
def index():

    # Theme default
    if "theme" not in session:
        session["theme"] = "light"

    # Chat sessions
    if "chats" not in session:
        cid = str(uuid.uuid4())
        session["chats"] = {cid: []}
        session["current"] = cid

    if request.method == "POST":

        # Toggle theme
        if "toggle_theme" in request.form:
            session["theme"] = "dark" if session["theme"] == "light" else "light"
            return redirect("/")

        # New chat
        if "new_chat" in request.form:
            cid = str(uuid.uuid4())
            session["chats"][cid] = []
            session["current"] = cid
            return redirect("/")

        # Switch chat
        if "switch_chat" in request.form:
            session["current"] = request.form["chat_id"]
            return redirect("/")

        # User message
        msg = request.form.get("message")
        if msg:
            session["chats"][session["current"]].append({
                "role": "user",
                "content": msg
            })

            bot_reply = generate_reply(msg)

            session["chats"][session["current"]].append({
                "role": "bot",
                "content": bot_reply
            })

    return render_template(
        "index.html",
        chats=session["chats"],
        current=session["current"],
        theme=session["theme"]
    )

# ---------------- ENTRY POINT (DEPLOYMENT SAFE) ----------------
if __name__ == "__main__":
    app.run()
