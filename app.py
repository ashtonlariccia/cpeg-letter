import os
import secrets

from flask import Flask, render_template, request

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["DESK_CODE"] = os.environ.get("DESK_CODE", "LETTER-8830")

EXAMPLES = [
    {
        "recipient": "the shop volunteers",
        "sender": "Maya",
        "note": "Thanks for staying late to cut the acrylic. The rover panel fits.",
    },
    {
        "recipient": "Jordan",
        "sender": "Devon",
        "note": "Thanks for covering the Thursday screening booth.",
    },
]

MAX_NOTE = 2000


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/")
def home():
    return render_template("home.html", examples=EXAMPLES, result=None, error=None)


@app.post("/")
def compose():
    recipient = (request.form.get("recipient") or "").strip()
    sender = (request.form.get("sender") or "").strip()
    note = request.form.get("note") or ""
    if not recipient or not sender or not note.strip():
        return render_template(
            "home.html",
            examples=EXAMPLES,
            result=None,
            error="Recipient, sender, and a note are required.",
        ), 400
    if len(note) > MAX_NOTE or len(recipient) > 120 or len(sender) > 120:
        return render_template(
            "home.html",
            examples=EXAMPLES,
            result=None,
            error="That note is too long to set on one card.",
        ), 400
    # The note is data passed into a fixed template, never template source.
    # Autoescaping in letter.html turns any {{ }} or <tags> into plain text.
    paragraphs = [p.strip() for p in note.replace("\r\n", "\n").split("\n\n") if p.strip()]
    rendered = render_template(
        "letter.html", recipient=recipient, sender=sender, paragraphs=paragraphs
    )
    return render_template("home.html", examples=EXAMPLES, result=rendered, error=None)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "3000")))
