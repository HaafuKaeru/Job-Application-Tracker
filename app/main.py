from flask import Flask, render_template
from flask_bootstrap import Bootstrap5
from sql import dataset
from data_manager import data


app = Flask(__name__)
app.register_blueprint(data)
app.config['SECRET_KEY'] = '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///job-listings.db'

Bootstrap5(app)
db = dataset.db
db.init_app(app)

with app.app_context():
    db.create_all()


# flask routes

@app.route("/")
def home():
    total = dataset.count_all()
    ghosted = dataset.count_ghosted()
    cv_rejected = dataset.count_cv_rejected()
    interviews = dataset.count_interviews()
    info = {
        "total": total,
        "ghosted": ghosted,
        "cv_rejected": cv_rejected,
        "interviews": interviews,
    }
    return render_template("index.html", sort=dataset.sorted_by, **info)


@app.route("/stats")
def stats():
    return render_template("stats.html")


@app.route("/tools")
def tools():
    return render_template("tools.html")


@app.route("/about")
def about():
    return render_template("about.html")


if __name__ == '__main__':
    app.run(debug=True)