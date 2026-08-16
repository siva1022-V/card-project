from flask import Flask, render_template, request, url_for
import uuid
import os
import qrcode
from werkzeug.utils import secure_filename

app = Flask(__name__)

cards = {}

UPLOAD_FOLDER = "static/uploads"
QR_FOLDER = "static/qr"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(QR_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Public HTTPS URL
PUBLIC_URL = os.environ.get(
    "PUBLIC_URL",
    "https://card-project-jvuj.onrender.com"
)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/next", methods=["POST"])
def next_page():
    name = request.form["name"]

    return render_template(
        "messages.html",
        name=name
    )


@app.route("/style", methods=["POST"])
def style_page():
    name = request.form["name"]
    message1 = request.form["message1"]
    message2 = request.form["message2"]
    message3 = request.form["message3"]
    note = request.form["note"]

    video = request.files.get("video")

    video_file = ""

    if video and video.filename:
        filename = secure_filename(video.filename)

        unique_name = str(uuid.uuid4()) + "_" + filename

        video.save(
            os.path.join(
                app.config["UPLOAD_FOLDER"],
                unique_name
            )
        )

        video_file = unique_name

    return render_template(
        "style.html",
        name=name,
        message1=message1,
        message2=message2,
        message3=message3,
        note=note,
        video=video_file
    )


@app.route("/final", methods=["POST"])
def final_page():

    name = request.form["name"]
    message1 = request.form["message1"]
    message2 = request.form["message2"]
    message3 = request.form["message3"]
    note = request.form["note"]
    style = request.form["style"]
    video = request.form.get("video", "")

    card_id = str(uuid.uuid4())[:8]

    cards[card_id] = {
        "name": name,
        "message1": message1,
        "message2": message2,
        "message3": message3,
        "note": note,
        "style": style,
        "video": video
    }

    # Public HTTPS URL for this card
    share_url = PUBLIC_URL + url_for(
        "share_card",
        card_id=card_id
    )

    # QR code file
    qr_filename = f"{card_id}.png"

    qr_path = os.path.join(
        QR_FOLDER,
        qr_filename
    )

    # Create QR
    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=4
    )

    qr.add_data(share_url)

    qr.make(fit=True)

    qr_image = qr.make_image()

    qr_image.save(qr_path)

    return render_template(
        "card.html",
        name=name,
        message1=message1,
        message2=message2,
        message3=message3,
        note=note,
        style=style,
        video=video,
        card_id=card_id,
        share_url=share_url,
        qr_filename=qr_filename
    )


@app.route("/share/<card_id>")
def share_card(card_id):

    if card_id not in cards:
        return "Card not found"

    card = cards[card_id]

    share_url = PUBLIC_URL + url_for(
        "share_card",
        card_id=card_id
    )

    qr_filename = f"{card_id}.png"

    return render_template(
        "card.html",
        name=card["name"],
        message1=card["message1"],
        message2=card["message2"],
        message3=card["message3"],
        note=card["note"],
        style=card["style"],
        video=card["video"],
        card_id=card_id,
        share_url=share_url,
        qr_filename=qr_filename
    )


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
        ssl_context="adhoc"
    )