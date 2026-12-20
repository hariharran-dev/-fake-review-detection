from flask import render_template

from api import app, comparison


@app.get("/")
def home():
    return render_template("index.html", comparison=comparison)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050)
