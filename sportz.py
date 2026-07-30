from flask import Flask, request, jsonify, render_template
from openai import OpenAI
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()

app = Flask(__name__)

# OpenAI client — reads the actual key from the OPENAI_API_KEY variable in .env
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise RuntimeError(
        "OPENAI_API_KEY is not set. Add it to your .env file as:\n"
        "OPENAI_API_KEY=your_key_here"
    )

client = OpenAI(api_key=api_key)

# Curated training focus for well-known athletes.
# If the user enters an athlete not in this list, the AI still generates
# a workout using general knowledge of that athlete's sport.
ATHLETES = {
    "LeBron James": {
        "sport": "Basketball",
        "focus": [
            "explosive power",
            "strength",
            "speed",
            "conditioning",
            "vertical jump"
        ]
    },
    "Cristiano Ronaldo": {
        "sport": "Soccer",
        "focus": [
            "speed",
            "agility",
            "endurance",
            "jumping ability",
            "core strength"
        ]
    },
    "Usain Bolt": {
        "sport": "Track",
        "focus": [
            "acceleration",
            "sprinting",
            "leg power",
            "explosiveness"
        ]
    },
    "Stephen Curry": {
        "sport": "Basketball",
        "focus": [
            "quickness",
            "balance",
            "conditioning",
            "coordination"
        ]
    },
    "Kyrie Irving": {
        "sport": "Basketball",
        "focus": [
            "dexterity",
            "balance",
            "footwork",
            "flexibility",
            "ball-handling"
        ]
    }
}


# Serve the homepage
@app.route("/")
def home():
    return render_template("index.html")


# Generate AI workout
@app.route("/workout", methods=["POST"])
def workout():

    data = request.get_json(silent=True) or {}

    athlete = (data.get("athlete") or "").strip()
    goal = (data.get("goal") or "").strip()

    if not athlete or not goal:
        return jsonify({"error": "Both an athlete and a training goal are required."}), 400

    # Look up curated focus data if we have it for this athlete
    athlete_info = ATHLETES.get(athlete)

    if athlete_info:
        context = (
            f"{athlete} plays {athlete_info['sport']} and is known for "
            f"{', '.join(athlete_info['focus'])}."
        )
    else:
        # Athlete isn't in our curated list — let the AI use its own
        # knowledge of the athlete's sport and playing style instead.
        context = (
            f"Use your knowledge of {athlete}'s sport and playing style "
            f"to inform the training focus."
        )

    prompt = f"""
You are a professional sports trainer.

The user wants to train like {athlete}.
{context}

Their training goal is:
{goal}

Create:
1. A warm-up.
2. Four workouts.
3. Explain why these workouts fit the goal.
4. Include a short safety reminder.
"""

    try:
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=prompt
        )

        return jsonify({
            "workout": response.output_text
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
