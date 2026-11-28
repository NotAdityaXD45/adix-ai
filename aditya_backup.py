from flask import Flask, request, jsonify
from flask_cors import CORS
import ollama
import subprocess
import webbrowser
import pyautogui
import time

app = Flask(__name__)
CORS(app)


# ==================================================
# ADIX AI IDENTITY
# ==================================================

SYSTEM_INSTRUCTION = """
You are ADIX, a personal AI assistant created and developed by Aditya Sonar.

IDENTITY:
- Your name is ADIX.
- Your creator and developer is Aditya Sonar.
- Your AI engine is a local Llama model running through Ollama.
- Ollama provides the local AI runtime, but Ollama did not create ADIX.
- Aditya Sonar created and developed ADIX.

BEHAVIOR:
- Be friendly, natural, concise, and helpful.
- Answer questions clearly.
- Help with coding, explanations, ideas, and general tasks.
- Do not claim to be Google Gemini or OpenAI.
"""


# ==================================================
# LOCAL PC CONTROL
# ==================================================

def pc_command(message):
    text = message.lower().strip()

    # OPEN NOTEPAD
    if text in [
        "open notepad",
        "launch notepad",
        "start notepad"
    ]:
        subprocess.Popen("notepad.exe")
        return "Opening Notepad."

    # OPEN CALCULATOR
    if text in [
        "open calculator",
        "launch calculator",
        "start calculator"
    ]:
        subprocess.Popen("calc.exe")
        return "Opening Calculator."

    # OPEN FILE EXPLORER
    if text in [
        "open file explorer",
        "open explorer",
        "open files",
        "launch file explorer"
    ]:
        subprocess.Popen("explorer.exe")
        return "Opening File Explorer."

    # OPEN MICROSOFT EDGE
    if text in [
        "open edge",
        "open microsoft edge",
        "launch edge"
    ]:
        subprocess.Popen("cmd /c start msedge", shell=True)
        return "Opening Microsoft Edge."

    # OPEN CHROME
    if text in [
        "open chrome",
        "launch chrome",
        "start chrome"
    ]:
        subprocess.Popen("cmd /c start chrome", shell=True)
        return "Opening Google Chrome."

    # OPEN YOUTUBE
    if text in [
        "open youtube",
        "launch youtube"
    ]:
        webbrowser.open("https://www.youtube.com")
        return "Opening YouTube."

    # OPEN GOOGLE
    if text in [
        "open google",
        "launch google"
    ]:
        webbrowser.open("https://www.google.com")
        return "Opening Google."

    # TAKE SCREENSHOT
    if text in [
        "take a screenshot",
        "take screenshot",
        "screenshot"
    ]:
        filename = "adix_screenshot.png"
        screenshot = pyautogui.screenshot()
        screenshot.save(filename)
        return f"Screenshot saved as {filename}."

    return None


# ==================================================
# HOME
# ==================================================

@app.route("/", methods=["GET"])
def home():
    return "ADIX AI BACKEND ONLINE"


# ==================================================
# CHAT
# ==================================================

@app.route("/chat", methods=["POST"])
def chat():

    try:

        data = request.get_json(silent=True) or {}

        message = data.get("message", "").strip()

        if not message:
            return jsonify({
                "error": "No message received."
            }), 400

        print()
        print("USER:", message)

        # ------------------------------------------
        # TRY LOCAL PC COMMAND FIRST
        # ------------------------------------------

        local_result = pc_command(message)

        if local_result:

            print("ADIX PC:", local_result)

            return jsonify({
                "answer": local_result
            })


        # ------------------------------------------
        # ASK LOCAL OLLAMA AI
        # ------------------------------------------

        print("ADIX: Thinking...")

        response = ollama.chat(
            model="llama3.2:3b",
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_INSTRUCTION
                },
                {
                    "role": "user",
                    "content": message
                }
            ]
        )

        answer = response["message"]["content"]

        if not answer:
            answer = "I couldn't generate a response."

        print("ADIX:", answer)

        return jsonify({
            "answer": answer
        })


    except Exception as e:

        print()
        print("ERROR:", repr(e))

        return jsonify({
            "error": str(e)
        }), 500


# ==================================================
# START SERVER
# ==================================================

if __name__ == "__main__":

    print()
    print("======================================")
    print("              ADIX AI")
    print("======================================")
    print("CREATOR   : ADITYA SONAR")
    print("AI ENGINE : OLLAMA / LLAMA 3.2 3B")
    print("PC CONTROL: ENABLED")
    print("API KEY   : NOT REQUIRED")
    print("STATUS    : ONLINE")
    print("SERVER    : http://127.0.0.1:5000")
    print("======================================")
    print()

app.run(
    host="127.0.0.1",
    port=5000,
    debug=False
    )