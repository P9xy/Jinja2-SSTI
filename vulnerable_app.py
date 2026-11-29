from flask import Flask, render_template_string, render_template, request

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def accueil():
    name=None
    message=None
    if request.method == "POST":
        name = request.form.get("name", "")
        message = render_template_string("Welcome " + name)
        return render_template("index.html", name=name, message=message)

    return render_template("index.html", name=name, message=message)


if __name__ == "__main__":
    app.run(debug=True)
