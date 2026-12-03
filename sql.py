from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Date, or_
from flask_sqlalchemy import SQLAlchemy


# create database
class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# configure table
class JobListing(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company: Mapped[str] = mapped_column(String)
    role: Mapped[str] = mapped_column(String)
    link: Mapped[str] = mapped_column(String)
    location: Mapped[str] = mapped_column(String)
    date: Mapped[str] = mapped_column(Date)
    site: Mapped[str] = mapped_column(String)
    cv_stage: Mapped[str] = mapped_column(String, nullable=True)
    interview_stage: Mapped[str] = mapped_column(String, nullable=True)


class DataSet:
    """
    Class used to access db, bundled with some query functions
    """
    def __init__(self):
        self.db = db
        self.sorted_by = "date"

    def sort_by(self, sort: str) -> list[JobListing]:
        table = []
        if sort == "company":
            key = JobListing.company
        elif sort == "role":
            key = JobListing.role
        elif sort == "location":
            key = JobListing.location
        else:
            key = JobListing.date
        for entry in self.db.session.query(JobListing).order_by(key):
            table.append(entry)
        self.sorted_by = sort
        return table

    def count_all(self) -> int:
        return self.db.session.query(JobListing.id).count()

    def count_ghosted(self) -> int:
        # TODO: this should only count empty entries after 4 weeks of submission
        results = self.db.session.execute(self.db.select(JobListing).where(JobListing.cv_stage == ""))
        return len(list(results.scalars()))

    def count_cv_accepted(self) -> int:
        results = self.db.session.execute(self.db.select(JobListing).where(JobListing.cv_stage == "Yes")).scalars()
        return len(list(results))

    def count_cv_rejected(self):
        results = self.db.session.execute(self.db.select(JobListing).where(JobListing.cv_stage == "No")).scalars()
        return len(list(results))

    def count_interviews(self) -> int:
        results = self.db.session.execute(self.db.select(JobListing).where(JobListing.interview_stage == "Yes")).scalars()
        return len(list(results))


# single instance used in all modules
dataset = DataSet()