import base64
import io
from flask import Flask, render_template, request, Response
from PIL import Image, ImageDraw
from pypdfium2 import PdfiumError
from inspect_pages import analyze, render
from fixtures import demo

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16*1024*1024


def preview(image, boxes):
    page = Image.fromarray(image)
    draw = ImageDraw.Draw(page)
    for x,y,w,h,_ in boxes:
        draw.rectangle((x-5,y-5,x+w+5,y+h+5), outline="#027c83",width=3)
    buf = io.BytesIO()
    page.save(buf,"JPEG",quality=90)
    return base64.b64encode(buf.getvalue()).decode()


@app.after_request
def private(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Security-Policy"] = "default-src 'none'; style-src 'unsafe-inline'; script-src 'self'; img-src data:; form-action 'self'; frame-ancestors 'none'"
    return response


@app.get("/sample.pdf")
def sample_pdf():
    return Response(demo(), mimetype="application/pdf")


@app.route("/", methods=["GET","POST"])
def index():
    sample = request.method == "GET"
    data = demo() if sample else request.files["scan"].read()
    if not data.startswith(b"%PDF-"):
        return "Choose a PDF.",400
    pages = []
    try:
        for i, image in enumerate(render(data),1):
            record = analyze(image)
            record["page"] = i
            marks = record["boxes"] if record["label"] == "Review" else []
            pages.append((record,preview(image,marks)))
    except (PdfiumError, ValueError, OSError):
        return "Use a readable, unencrypted PDF with 1–24 standard pages.",400
    return render_template("index.html", pages=pages, records=[r for r,_ in pages], sample=sample)


if __name__ == "__main__":
    app.run(host="127.0.0.1",port=5062,debug=False)
