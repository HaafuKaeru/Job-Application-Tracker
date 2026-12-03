from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired
from wtforms import StringField, URLField, SelectField, SubmitField
from wtforms.validators import InputRequired, URL


class AutoEntry(FlaskForm):
    url = URLField("Job Posting Link", validators=[InputRequired(), URL()])
    is_recruiter = SelectField("Is this from a Recruiting company?", choices=["No", "Yes"], default="No")
    submit = SubmitField("Submit")


class ManualEntry(FlaskForm):

    location_choices = ["Glasgow", "Edinburgh", "Remote", "Unspecified"]
    website_choices = ["Direct", "Indeed"]

    company = StringField("Company Name", validators=[InputRequired()])
    role = StringField("Role Title", validators=[InputRequired()])
    location = SelectField("Job Location", choices=[*location_choices], validators=[InputRequired()])
    website = SelectField("Job Board Website", choices=[*website_choices], validators=[InputRequired()])
    submit = SubmitField("Submit")


class EditEntry(FlaskForm):
    company = StringField("Company Name", validators=[InputRequired()])
    role = StringField("Role Title", validators=[InputRequired()])
    location = StringField("Job Location", validators=[InputRequired()])
    website = StringField("Job Board Website", validators=[InputRequired()])
    url = URLField("Job Posting Link", validators=[InputRequired(), URL()])
    cv_stage = StringField("Did you pass the CV stage?")
    interview_stage = StringField("Did you get any interview?")
    submit = SubmitField("Confirm Changes")


class ImportCSV(FlaskForm):
    file = FileField("Select the file to import", validators=[FileRequired()])  # filerequired not working?
    submit = SubmitField("Import")