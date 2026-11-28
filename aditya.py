from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

import os
import re
import uuid
import subprocess
import webbrowser
import traceback

import ollama
import pyautogui

# ==================================================
# ADIX CONFIGURATION
# ==================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_MODEL = "stabilityai/sd-turbo"
IMAGE_FOLDER = os.path.join(BASE_DIR, "generated_images")
OLLAMA_MODEL = "llama3.2:3b"

os.makedirs(IMAGE_FOLDER, exist_ok=True)

app = Flask(__name__)
CORS(app)

_image_pipe = None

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
# IMAGE GENERATION
# ==================================================

def get_image_pipe():
    """Load SD-Turbo once, then reuse it for later image requests."""
    global _image_pipe

    if _image_pipe is not None:
        return _image_pipe

    print("\nADIX: Loading SD-Turbo. The first load may take a while...")

    try:
        import torch
        from diffusers import AutoPipelineForText2Image

        # This configuration uses the CPU and avoids requiring a CUDA GPU.
        pipe = AutoPipelineForText2Image.from_pretrained(
            IMAGE_MODEL,
            torch_dtype=torch.float32,
            low_cpu_mem_usage=True
        )

        pipe.to("cpu")
        pipe.enable_attention_slicing("max")

        _image_pipe = pipe
        print("ADIX: SD-Turbo loaded successfully.")
        return _image_pipe

    except Exception as error:
        print("IMAGE MODEL LOAD ERROR:", repr(error))
        raise RuntimeError(
            "Could not load SD-Turbo. Check that torch, diffusers, "
            "transformers and accelerate are installed, and that the "
            "model files have finished downloading. Original error: "
            + str(error)
        ) from error


def is_image_request(message):
    text = message.lower().strip()

    patterns = [
        r"^(please\s+)?create\s+(an?\s+)?image\b",
        r"^(please\s+)?generate\s+(an?\s+)?image\b",
        r"^(please\s+)?make\s+(an?\s+)?image\b",
        r"^(please\s+)?draw\s+(an?\s+)?image\b",
        r"^(please\s+)?create\s+a\s+picture\b",
        r"^(please\s+)?generate\s+a\s+picture\b",
        r"^(please\s+)?make\s+a\s+picture\b",
        r"^(please\s+)?draw\s+a\s+picture\b",
        r"^image\s+of\b",
    ]

    return any(re.search(pattern, text) for pattern in patterns)


def extract_image_prompt(message):
    text = message.strip()

    prefixes = [
        "please create an image of ",
        "please create an image ",
        "please generate an image of ",
        "please generate an image ",
        "please make an image of ",
        "please make an image ",
        "please draw an image of ",
        "please draw an image ",
        "create an image of ",
        "create an image ",
        "create image of ",
        "create image ",
        "generate an image of ",
        "generate an image ",
        "generate image of ",
        "generate image ",
        "make an image of ",
        "make an image ",
        "make image of ",
        "make image ",
        "draw an image of ",
        "draw an image ",
        "draw image of ",
        "draw image ",
        "create a picture of ",
        "create a picture ",
        "generate a picture of ",
        "generate a picture ",
        "make a picture of ",
        "make a picture ",
        "draw a picture of ",
        "draw a picture ",
        "image of ",
    ]

    lowered = text.lower()

    for prefix in prefixes:
        if lowered.startswith(prefix):
            return text[len(prefix):].strip()

    return text


def generate_image(prompt):
    if not prompt:
        raise ValueError("The image prompt is empty.")

    pipe = get_image_pipe()

    print("\nADIX IMAGE PROMPT:", prompt)
    print("ADIX: Generating image...")

    result = pipe(
        prompt=prompt,
        num_inference_steps=1,
        guidance_scale=0.0,
        height=512,
        width=512
    )

    image = result.images[0]

    filename = "adix_" + uuid.uuid4().hex[:12] + ".png"
    filepath = os.path.join(IMAGE_FOLDER, filename)

    image.save(filepath)

    print("ADIX IMAGE SAVED:", filepath)
    return filename


@app.route("/generated/<path:filename>", methods=["GET"])
def generated_image(filename):
    return send_from_directory(IMAGE_FOLDER, filename)


@app.route("/generate-image", methods=["POST"])
def generate_image_route():
    try:
        data = request.get_json(silent=True) or {}
        prompt = str(data.get("prompt", "")).strip()

        if not prompt:
            return jsonify({"error": "No image prompt received."}), 400

        filename = generate_image(prompt)

        return jsonify({
            "answer": "Image created: " + prompt,
            "image_url": "/generated/" + filename
        })

    except Exception as error:
        print("\nIMAGE ERROR:", repr(error))
        traceback.print_exc()
        return jsonify({"error": str(error)}), 500


# ==================================================
# LOCAL PC COMMANDS
# ==================================================

def pc_command(message):
    text = message.lower().strip()

    if text in ["open notepad", "launch notepad", "start notepad"]:
        subprocess.Popen(["notepad.exe"])
        return "Opening Notepad."

    if text in ["open calculator", "launch calculator", "start calculator"]:
        subprocess.Popen(["calc.exe"])
        return "Opening Calculator."

    if text in [
        "open file explorer",
        "open explorer",
        "open files",
        "launch file explorer"
    ]:
        subprocess.Popen(["explorer.exe"])
        return "Opening File Explorer."

    if text in ["open edge", "open microsoft edge", "launch edge"]:
        subprocess.Popen("cmd /c start msedge", shell=True)
        return "Opening Microsoft Edge."

    if text in ["open chrome", "launch chrome", "start chrome"]:
        subprocess.Popen("cmd /c start chrome", shell=True)
        return "Opening Google Chrome."

    if text in ["open youtube", "launch youtube"]:
        webbrowser.open("https://www.youtube.com")
        return "Opening YouTube."

    if text in ["open google", "launch google"]:
        webbrowser.open("https://www.google.com")
        return "Opening Google."

    if text in ["take a screenshot", "take screenshot", "screenshot"]:
        filename = os.path.join(BASE_DIR, "adix_screenshot.png")
        screenshot = pyautogui.screenshot()
        screenshot.save(filename)
        return "Screenshot saved as adix_screenshot.png."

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
        message = str(data.get("message", "")).strip()

        if not message:
            return jsonify({"error": "No message received."}), 400

        print("\nUSER:", message)

        # Image requests are handled before normal chat.
        if is_image_request(message):
            prompt = extract_image_prompt(message)

            if not prompt:
                return jsonify({
                    "answer": "Please tell me what image you want me to create."
                })

            filename = generate_image(prompt)

            return jsonify({
                "answer": "Image created: " + prompt,
                "image_url": "/generated/" + filename
            })

        # Run supported local commands.
        local_result = pc_command(message)

        if local_result:
            print("ADIX PC:", local_result)
            return jsonify({"answer": local_result})

        # Normal AI chat through Ollama.
        print("ADIX: Thinking...")

        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_INSTRUCTION},
                {"role": "user", "content": message}
            ]
        )

        answer = response.get("message", {}).get("content", "")
        if not answer:
            answer = "I couldn't generate a response."

        print("ADIX:", answer)
        return jsonify({"answer": answer})

    except Exception as error:
        print("\nADIX BACKEND ERROR:", repr(error))
        traceback.print_exc()
        return jsonify({"error": str(error)}), 500


# ==================================================
# START SERVER
# ==================================================

if __name__ == "__main__":
    print()
    print("======================================")
    print("              ADIX AI")
    print("======================================")
    print("CREATOR      : ADITYA SONAR")
    print("AI ENGINE    : OLLAMA / LLAMA 3.2 3B")
    print("IMAGE ENGINE : SD-TURBO")
    print("PC CONTROL   : ENABLED")
    print("API KEY      : NOT REQUIRED")
    print("STATUS       : ONLINE")
    print("SERVER       : http://127.0.0.1:5000")
    print("======================================")
    print()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
