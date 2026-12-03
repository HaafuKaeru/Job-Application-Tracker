from flask import Blueprint, redirect, url_for, render_template, request
from sql import JobListing, dataset
from forms import AutoEntry, ManualEntry, EditEntry
from tools_manager import write_into_csv
from web_scraper import LinkedinScraper, TotalJobsScraper, ReedScraper, WelcomeToTheJungleScraper
from date_calculator import DateCalculator
from logger import logger


db = dataset.db
data = Blueprint("data", __name__)


# helper functions

def insert_new_entry(company, is_recruiter, role, link, location, site) -> None:
    if is_recruiter.lower() == "yes":
        company = f"N/A [{company}]"
    date = DateCalculator().get_date()

    new_entry = JobListing(
        company = company,
        role = role,
        link = link,
        location = location,
        date = date,
        site = site,
        cv_stage = "",
        interview_stage = "",
    )
    db.session.add(new_entry)
    db.session.commit()
    logger.info("New job application entry added.")


# flask routes

@data.route("/database")
def database():
    sort = request.args.get("sort_by")
    table = dataset.sort_by(sort)
    # create backup csv file each time this page is rendered
    write_into_csv(f"instance/backup/job-listings.csv")  # only works on hard refresh?
    return render_template("database.html", table=table, sort_by=dataset.sorted_by)


@data.route("/database/add-auto", methods=['GET', 'POST'])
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
        insert_new_entry(
            company      = page_scraper.get_company_name(),
            is_recruiter = auto_form.is_recruiter.data,
            role         = page_scraper.get_position_name(),
            link         = link,
            location     = page_scraper.get_location(),
            site         = page_scraper.site
        )
        return redirect(url_for("data.database", sort_by=dataset.sorted_by))
    return render_template("add-auto.html", auto_form=auto_form)


@data.route("/database/add-manual", methods=['GET', 'POST'])
def add_manual():
    manual_form = ManualEntry()
    if manual_form.validate_on_submit():
        insert_new_entry(
            company      = manual_form.company.data,
            is_recruiter = request.args.get("is_recruiter"),
            role         = manual_form.role.data,
            link         = request.args.get("url"),
            location     = manual_form.location.data,
            site         = manual_form.website.data
        )
        return redirect(url_for("data.database", sort_by=dataset.sorted_by))
    return render_template("add-manual.html", manual_form=manual_form)


@data.route("/database/edit", methods=['GET', 'POST'])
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


@data.route("/database/remove")
def remove():
    """
    Remove a single entry from database
    """
    _id = request.args.get("id")
    entry_to_remove = db.get_or_404(JobListing, _id)
    db.session.delete(entry_to_remove)
    db.session.commit()
    logger.info("Job application entry removed.")
    return redirect(url_for("data.database", sort_by=dataset.sorted_by))