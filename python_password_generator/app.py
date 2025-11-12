from flask import Flask, render_template, request
from generate import generate_password

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    password = None
    if request.method == "POST":
        length = int(request.form.get("length", 12))
        use_upper = "useupper" in request.form
        use_digits = "usedigits" in request.form
        use_symbols = "usesymbols" in request.form

        password = generate_password(length, use_upper, use_digits, use_symbols)

    return render_template("index.html", password=password)


if __name__ == "__main__":
    app.run(debug=True)