from flask import Blueprint, redirect, url_for, render_template, request
from sql import JobListing, dataset
from date_calculator import DateCalculator
from forms import ImportCSV
from logger import logger
from functools import wraps
import csv
import datetime as dt
import pathlib


db = dataset.db
tools = Blueprint("tools", __name__)


# helper functions and decorators

def write_into_csv(filename: str) -> None | str:
    try:
        with open(filename, 'w', newline='') as csvfile:
            query = db.session.query(
                JobListing.company,
                JobListing.role,
                JobListing.link,
                JobListing.location,
                JobListing.date,
                JobListing.site,
                JobListing.cv_stage,
                JobListing.interview_stage,
            )
            file_writer = csv.writer(csvfile)
            file_writer.writerow(("company", "role", "link", "location", "date", "site", "cv_stage", "interview_stage"))
            for row in query:
                file_writer.writerow(row)
        print(f"Successfully created '{filename}'")
        # logger.info(f"Successfully created {filename}")  # not working...
    except PermissionError as e:
        msg = f"The csv file with name {filename} is currently open. Please close it and refresh the page."
        return render_template("error-page.html", python_error=e, custom_msg=msg)


def backup_on_post(func):  # does not work 100% of the time, why?
    @wraps(func)
    def wrapper():
        if request.method == 'POST':
            write_into_csv(f"instance/backup/job-listings.csv")
            obj = DateCalculator()
            date = obj.get_date()
            time = obj.get_time()
            print(f"Latest backup: {date} {time}")
        return func()
    return wrapper


# flask routes

@tools.route("/tools")
def tools_page():
    return render_template("tools.html", import_form=ImportCSV())


@tools.route("/tools/export-to-csv")
def export_to_csv():
    today = DateCalculator().get_date().date()
    # export to Downloads folder in windows
    downloads_dir = str(pathlib.Path.home() / "Downloads")
    filename = downloads_dir + f"\Job-Applications-Data-{str(today)}.csv"
    write_into_csv(filename)

    return redirect(url_for("tools"))


@tools.route("/tools/import-from-csv", methods=['POST'])
def import_from_csv():
    # TODO: dive into: https://blog.miguelgrinberg.com/post/handling-file-uploads-with-flask
    import_form = ImportCSV()
    if import_form.validate_on_submit():
        a = import_form.file.data.path
        filename = 'instance/' + import_form.file.data.filename
        if "csv" in filename:
            with open(filename, newline='') as csvfile:
                file_reader = csv.reader(csvfile)
                header = next(file_reader, None)
                for line in file_reader:
                    entry = JobListing(
                        **{header[i]: line[i] for i in range(len(line))}
                    )
                    entry.date = dt.datetime.strptime(entry.date, "%d/%m/%Y")
                    db.session.add(entry)
                    db.session.commit()
    return redirect(url_for("tools"))


@tools.route("/tools/delete")
def delete():
    """
    Delete entire database
    """
    JobListing.query.delete()
    db.session.commit()
    return redirect(url_for("tools"))