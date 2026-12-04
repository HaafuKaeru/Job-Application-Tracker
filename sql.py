from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Date
from flask_sqlalchemy import SQLAlchemy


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

    def sort_by(self, sort: str, order: str) -> list[JobListing]:
        table = []
        if sort == "company":
            key = JobListing.company
        elif sort == "role":
            key = JobListing.role
        elif sort == "location":
            key = JobListing.location
        else:
            key = JobListing.date
        if order == "desc":
            key = key.desc()
        for entry in self.db.session.query(JobListing).order_by(key):
            table.append(entry)
        self.sorted_by = sort
        self.sorted_order = order
        return table

    def count_all(self) -> int:
        return self.db.session.query(JobListing.id).count()

    def count_ghosted(self) -> int:
        # TODO: this should only count empty entries after 4 weeks of submission
        results = self.db.session.execute(self.db.select(JobListing).where(JobListing.interview_invited == ""))
        return len(list(results.scalars()))

    def count_cv_rejected(self):
        results = self.db.session.execute(self.db.select(JobListing).where(JobListing.interview_invited == "No")).scalars()
        return len(list(results))

    def count_interviews(self) -> int:
        results = self.db.session.execute(self.db.select(JobListing).where(JobListing.interview_invited == "Yes")).scalars()
        return len(list(results))


# unique instance used in all modules
dataset = DataSet()