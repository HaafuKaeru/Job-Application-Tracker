from flask import Flask, render_template, send_from_directory
from flask_bootstrap import Bootstrap5
from sql import dataset
from data_manager import data
from tools_manager import tools
from stats_manager import applications_per_month, applications_status, applications_per_site


app = Flask(__name__)
app.register_blueprint(data)
app.register_blueprint(tools)
app.config['SECRET_KEY'] = '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///job-listings.db'
app.config["UPLOAD_FOLDER"] = "instance/export/"

Bootstrap5(app)
db = dataset.db
db.init_app(app)

with app.app_context():
    db.create_all()


# flask routes

@app.route("/")
def home():
    info = {
        "total": dataset.count_all(),
        "waiting": dataset.count_waiting(),
        "ghosted": dataset.count_ghosted(),
        "cv_rejected": dataset.count_cv_rejected(),
        "interviews": dataset.count_interviews(),
    }
    return render_template("index.html", sort=dataset.sorted_by, order=dataset.sorted_order, **info)


@app.route("/stats")
def stats():
    applications_per_month()
    applications_status()
    applications_per_site()
    return render_template("stats.html")


@app.route("/about")
def about():
    return render_template("about.html")


if __name__ == '__main__':
    app.run(debug=True)