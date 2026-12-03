from flask import Blueprint, redirect, url_for, render_template, request
from sql import JobListing, dataset
from forms import AutoEntry, ManualEntry, EditEntry
from web_scraper import LinkedinScraper, TotalJobsScraper, ReedScraper, WelcomeToTheJungleScraper
from date_calculator import DateCalculator
from logger import logger
import csv
import datetime as dt


db = dataset.db
data = Blueprint("data", __name__)


@data.route("/tools/import-from-csv")
def import_from_csv():
    # TODO: add file selector
    filename = "job_applications.csv"
    with open(filename, newline="") as csvfile:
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


@data.route("/tools/export-to-csv")
def export_to_csv():
    # TODO: implement csv exporter
    pass


@data.route("/tools/database")
def database():
    sort = request.args.get("sort_by")
    table = dataset.sort_by(sort)
    return render_template("database.html", table=table, sort_by=dataset.sorted_by)


@data.route("/tools/database/add")
def add():
    return render_template("add.html", auto_form=AutoEntry())


@data.route("/tools/database/add", methods=['POST'])
def add_auto():
    auto_form = AutoEntry()
    if auto_form.validate_on_submit():
        # check url
        link = auto_form.url.data
        if "linkedin" in link:
            page_scraper = LinkedinScraper(link)
        elif "totaljobs" in link:
            page_scraper = TotalJobsScraper(link)
        elif "reed" in link:
            page_scraper = ReedScraper(link)
        elif "welcome" in link:
            page_scraper = WelcomeToTheJungleScraper(link)
        else:
            logger.error("Automatic web scraping is not supported for this website.")
            return redirect(url_for("data.add_manual", url=link, is_recruiter=auto_form.is_recruiter.data))

        company_name = page_scraper.get_company_name()
        is_recruiter = auto_form.is_recruiter.data
        if is_recruiter.lower() == "yes":
            company_name = f"N/A [{company_name}]"

        location = page_scraper.get_location()
        position_name = page_scraper.get_position_name()

        date_calculator = DateCalculator()
        date = date_calculator.get_date()

        new_entry = JobListing(
            company = company_name,
            role = position_name,
            link = link,
            location = location,
            date = date,
            site = page_scraper.site,
            cv_stage = "",
            interview_stage = "",
        )
        db.session.add(new_entry)
        db.session.commit()
        logger.info("New job application entry added.")
        return redirect(url_for("data.database", sort_by=dataset.sorted_by))

    return render_template("add.html", auto_form=auto_form)


@data.route("/tools/database/add-manual", methods=['GET', 'POST'])
def add_manual():
    manual_form = ManualEntry()
    if manual_form.validate_on_submit():

        url = request.args.get("url")
        is_recruiter = request.args.get("is_recruiter")
        company_name = manual_form.company.data
        if is_recruiter.lower() == "yes":
            company_name = f"N/A [{company_name}]"

        date_calculator = DateCalculator()
        date = date_calculator.get_date()

        new_entry = JobListing(
            company = company_name,
            role = manual_form.role.data,
            link = url,
            location = manual_form.location.data,
            date = date,
            site = manual_form.website.data,
            cv_stage = "",
            interview_stage = "",
        )
        db.session.add(new_entry)
        db.session.commit()
        logger.info("New job application entry added.")
        return redirect(url_for("data.database", sort_by=dataset.sorted_by))

    return render_template("add-manual.html", manual_form=manual_form)


@data.route("/tools/database/edit", methods=['GET', 'POST'])
def edit():
    _id = request.args.get("id")
    entry_to_edit = db.get_or_404(JobListing, _id)
    edit_form = EditEntry(
        company = entry_to_edit.company,
        role = entry_to_edit.role,
        location = entry_to_edit.location,
        website = entry_to_edit.site,
        url = entry_to_edit.link,
        cv_stage = entry_to_edit.cv_stage,
        interview_stage = entry_to_edit.interview_stage
    )
    if edit_form.validate_on_submit():
        entry_to_edit.company = edit_form.company.data
        entry_to_edit.role = edit_form.role.data
        entry_to_edit.location = edit_form.location.data
        entry_to_edit.website = edit_form.website.data
        entry_to_edit.url = edit_form.url.data
        entry_to_edit.cv_stage = edit_form.cv_stage.data
        entry_to_edit.interview_stage = edit_form.interview_stage.data
        db.session.commit()
        logger.info("Job application entry edited.")
        return redirect(url_for("data.database", sort_by=dataset.sorted_by))
    return render_template("edit.html", id=_id, edit_form=edit_form)


@data.route("/tools/database/remove")
def remove():
    _id = request.args.get("id")
    entry_to_remove = db.get_or_404(JobListing, _id)
    db.session.delete(entry_to_remove)
    db.session.commit()
    logger.info("Job application entry removed.")
    return redirect(url_for("data.database", sort_by=dataset.sorted_by))


@data.route("/tools/delete")
def delete():
    JobListing.query.delete()
    db.session.commit()
    return redirect(url_for("tools"))