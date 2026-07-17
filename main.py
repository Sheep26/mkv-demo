from flask import Flask, render_template
import os

app = Flask(__name__)
media = os.listdir('media')

@app.route("/")
def index():
    return "Hello world"

if __name__ == "__main__":
    app.run("0.0.0.0", 8080)