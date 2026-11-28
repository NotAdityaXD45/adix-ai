// ==========================================
// ADIX AI
// ==========================================

const startup = document.getElementById("startup");
const startupText = document.getElementById("startupText");
const startupProgress = document.getElementById("startupProgress");
const startupPercent = document.getElementById("startupPercent");

const app = document.getElementById("app");

const input = document.getElementById("input");
const send = document.getElementById("send");
const mic = document.getElementById("mic");

const messages = document.getElementById("messages");
const welcome = document.getElementById("welcome");

const voiceOrb = document.getElementById("voiceOrb");

const newChat = document.getElementById("newChat");
const newChatSide = document.getElementById("newChatSide");


// ==========================================
// STARTUP
// ==========================================

app.style.display = "none";

const startupStages = [
    ["INITIALIZING ADIX...", 15],
    ["CONNECTING NEURAL NETWORK...", 42],
    ["LOADING AI CORE...", 68],
    ["SYSTEM ONLINE", 100]
];

let startupStage = 0;


function runStartup() {

    if (startupStage >= startupStages.length) {

        setTimeout(() => {

            startup.style.opacity = "0";

            setTimeout(() => {

                startup.style.display = "none";

                app.style.display = "flex";

                input.focus();

            }, 800);

        }, 600);

        return;
    }


    const stage =
        startupStages[startupStage];


    startupText.textContent =
        stage[0];

    startupPercent.textContent =
        stage[1] + "%";

    startupProgress.style.width =
        stage[1] + "%";


    startupStage++;


    setTimeout(
        runStartup,
        750
    );
}


runStartup();


// ==========================================
// ADD MESSAGE
// ==========================================

function addMessage(text, type) {

    welcome.style.display = "none";

    messages.style.display = "block";


    const message =
        document.createElement("div");


    message.className =
        "message " + type;


    const label =
        document.createElement("div");


    label.className =
        "message-label";


    label.textContent =
        type === "user"
            ? "YOU"
            : "ADIX";


    const content =
        document.createElement("div");


    content.textContent = text;


    message.appendChild(label);

    message.appendChild(content);


    messages.appendChild(message);


    messages.scrollTop =
        messages.scrollHeight;


    return message;
}


// ==========================================
// THINKING
// ==========================================

function addThinking() {

    welcome.style.display = "none";

    messages.style.display = "block";


    const message =
        document.createElement("div");


    message.className =
        "message ai";


    message.id =
        "thinkingMessage";


    message.innerHTML = `
        <div class="message-label">
            ADIX
        </div>

        <div>
            Thinking<span class="thinking-dots">...</span>
        </div>
    `;


    messages.appendChild(message);


    messages.scrollTop =
        messages.scrollHeight;


    return message;
}


// ==========================================
// SPEAKING
// ==========================================

function stopSpeaking() {

    if ("speechSynthesis" in window) {

        speechSynthesis.cancel();

    }


    voiceOrb.classList.remove(
        "speaking"
    );
}


function adixSpeak(text) {

    if (
        !("speechSynthesis" in window)
    ) {

        console.log(
            "Speech synthesis unavailable."
        );

        return;
    }


    stopSpeaking();


    voiceOrb.classList.add(
        "speaking"
    );


    const speech =
        new SpeechSynthesisUtterance(text);


    speech.lang = "en-IN";

    speech.rate = 0.95;

    speech.pitch = 0.9;

    speech.volume = 1;


    speech.onend = () => {

        voiceOrb.classList.remove(
            "speaking"
        );

    };


    speech.onerror = () => {

        voiceOrb.classList.remove(
            "speaking"
        );

    };


    speechSynthesis.speak(
        speech
    );
}


// ==========================================
// SEND TO GEMINI
// ==========================================

async function processCommand(command) {

    command =
        command.trim();


    if (!command) {

        return;
    }


    addMessage(
        command,
        "user"
    );


    input.value = "";

    input.style.height =
        "42px";


    const thinking =
        addThinking();


    send.disabled = true;

    input.disabled = true;


    try {

        const controller =
            new AbortController();


        const timeout =
            setTimeout(() => {

                controller.abort();

            }, 30000);


        const response =
            await fetch(
                "http://127.0.0.1:5000/chat",
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({
                        message: command
                    }),

                    signal:
                        controller.signal
                }
            );


        clearTimeout(timeout);


        let data;


        try {

            data =
                await response.json();

        } catch {

            data = {};

        }


        if (thinking) {

            thinking.remove();

        }


        if (!response.ok) {

            addMessage(
                "ADIX backend error:\n\n" +
                (
                    data.error ||
                    "Unknown server error."
                ),
                "ai"
            );

            return;
        }


        const answer =
            data.answer ||
            "I didn't receive an answer.";


        addMessage(
            answer,
            "ai"
        );


        // ADIX VOICE
        adixSpeak(answer);

    }


    catch (error) {

        console.error(
            "ADIX ERROR:",
            error
        );


        if (thinking) {

            thinking.remove();

        }


        let errorMessage =
            "I couldn't connect to ADIX.";


        if (
            error.name ===
            "AbortError"
        ) {

            errorMessage =
                "The AI took too long to respond. Please try again.";

        }


        else if (
            error.message &&
            error.message.includes(
                "Failed to fetch"
            )
        ) {

            errorMessage =
                "The ADIX Python backend is not running.\n\n" +
                "Open a terminal and run:\n" +
                "python aditya.py";

        }


        addMessage(
            errorMessage,
            "ai"
        );

    }


    finally {

        send.disabled = false;

        input.disabled = false;

        input.focus();

    }
}


// ==========================================
// SEND BUTTON
// ==========================================

send.addEventListener(
    "click",
    () => {

        processCommand(
            input.value
        );

    }
);


// ==========================================
// ENTER TO SEND
// ==========================================

input.addEventListener(
    "keydown",
    (event) => {

        if (
            event.key === "Enter" &&
            !event.shiftKey
        ) {

            event.preventDefault();

            processCommand(
                input.value
            );

        }

    }
);


// ==========================================
// NEW CHAT
// ==========================================

function resetChat() {

    stopSpeaking();


    messages.innerHTML = "";

    messages.style.display =
        "none";


    welcome.style.display =
        "flex";


    input.value = "";

    input.style.height =
        "42px";


    input.focus();
}


newChat.addEventListener(
    "click",
    resetChat
);


if (newChatSide) {

    newChatSide.addEventListener(
        "click",
        resetChat
    );

}


// ==========================================
// QUICK SUGGESTIONS
// ==========================================

document
    .querySelectorAll(
        ".suggestions button"
    )
    .forEach(button => {

        button.addEventListener(
            "click",
            () => {

                input.value =
                    button.dataset.prompt;

                input.focus();

            }
        );

    });


// ==========================================
// MICROPHONE
// ==========================================

const SpeechRecognition =
    window.SpeechRecognition ||
    window.webkitSpeechRecognition;


if (SpeechRecognition) {

    const recognition =
        new SpeechRecognition();


    recognition.lang =
        "en-IN";


    recognition.continuous =
        false;


    recognition.interimResults =
        false;


    let listening = false;


    mic.addEventListener(
        "click",
        () => {

            if (listening) {

                return;

            }


            try {

                recognition.start();

            }

            catch (error) {

                console.log(
                    "Microphone:",
                    error
                );

            }

        }
    );


    recognition.onstart =
        () => {

            listening = true;

            mic.textContent =
                "🔴";

        };


    recognition.onresult =
        (event) => {

            const text =
                event
                    .results[0][0]
                    .transcript;


            input.value =
                text;


            mic.textContent =
                "🎙";


            processCommand(
                text
            );

        };


    recognition.onend =
        () => {

            listening = false;

            mic.textContent =
                "🎙";

        };


    recognition.onerror =
        (event) => {

            console.log(
                "Microphone error:",
                event.error
            );


            listening = false;

            mic.textContent =
                "🎙";

        };

}


else {

    mic.addEventListener(
        "click",
        () => {

            alert(
                "Voice recognition is not supported in this browser."
            );

        }
    );

}


// ==========================================
// TEXTAREA AUTO RESIZE
// ==========================================

input.addEventListener(
    "input",
    () => {

        input.style.height =
            "auto";


        input.style.height =
            Math.min(
                input.scrollHeight,
                130
            ) + "px";

    }
);