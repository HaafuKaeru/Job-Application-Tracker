from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Date, func
from sqlalchemy.engine import Result
from flask_sqlalchemy import SQLAlchemy
from date_calculator import DateCalculator


# create database
class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)


# configure table
class JobListing(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    company: Mapped[str]
    role: Mapped[str]
    link: Mapped[str]
    location: Mapped[str]
    date: Mapped[str] = mapped_column(Date)
    site: Mapped[str]
    interview_invited: Mapped[str | None]


class DataSet:
    """
    Class used to access db, bundled with some query functions
    """
    def __init__(self):
        self.db = db
        self.sorted_by = "date"
        self.sorted_order = "asc"
        self.date_class = DateCalculator()
        # assume if no answer after 6 weeks, submission has been ignored
        self.threshold_day = self.date_class.get_past_date(6, "W")

    def select_where(self, *args, count=False) -> int | Result:
        query = self.db.session.execute(
            self.db.select(JobListing).where(
                *args
            )
        )
        if count:
            return len(list(query.scalars()))
        return query

    def sort_by(self, sort: str, order: str) -> list[JobListing]:
        key = getattr(JobListing, sort)
        if order == "desc":
            key = key.desc()

        table = []
        for entry in self.db.session.query(JobListing).order_by(key):
            table.append(entry)
        self.sorted_by = sort
        self.sorted_order = order
        return table

    def count_all(self) -> int:
        return self.db.session.query(JobListing.id).count()

    def count_waiting(self) -> int:
        return self.select_where(
            JobListing.interview_invited == "",
            JobListing.date > self.threshold_day,
            count=True
        )

    def count_ghosted(self) -> int:
        return self.select_where(
            JobListing.interview_invited == "",
            JobListing.date < self.threshold_day,
            count=True
        )

    def count_cv_rejected(self):
        return self.select_where(
            JobListing.interview_invited == "No",
            count=True
        )

    def count_interviews(self) -> int:
        return self.select_where(
            JobListing.interview_invited == "Yes",
            count=True
        )

    def count_applications_per(self, period: str) -> list:
        if period == "month":
            result = []
            query = (self.db.session.query(JobListing.date, func.count(JobListing.id))
                     .group_by(func.strftime("%Y-%m", JobListing.date)).all())
            for data in query:
                formatted_month = self.date_class.format_to_str(data[0], "%B %Y")
                result.append((formatted_month, data[1]))
            return result

    def count_applications_per_site(self) -> dict:
        queries = [
            ("Waiting", self.db.session.query(JobListing.site, func.count(JobListing.id))
                 .where(JobListing.interview_invited == "", JobListing.date > self.threshold_day)
                 .group_by(JobListing.site).all()),
            ("Ghosted", self.db.session.query(JobListing.site, func.count(JobListing.id))
                 .where(JobListing.interview_invited == "", JobListing.date < self.threshold_day)
                 .group_by(JobListing.site).all()),
            ("CV Rejected", self.db.session.query(JobListing.site, func.count(JobListing.id))
                 .where(JobListing.interview_invited == "No")
                 .group_by(JobListing.site).all()),
            ("Interviews", self.db.session.query(JobListing.site, func.count(JobListing.id))
                 .where(JobListing.interview_invited == "Yes")
                 .group_by(JobListing.site).all()),
        ]

        result = {
            q[0]: {t[0]: 0 for t in queries} for q in self.db.session.query(JobListing.site)
        }
        for label, query in queries:
            for site, site_data in result.items():
                for data in query:
                    if data[0] == site:
                        site_data.update({label: data[1]})

        return result


# unique instance used in all modules
dataset = DataSet()