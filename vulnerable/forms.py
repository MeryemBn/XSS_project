from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, DateTimeField, PasswordField, BooleanField
from wtforms.validators import DataRequired, Length

class LoginForm(FlaskForm):
    username = StringField('Nom', validators=[DataRequired(), Length(min=2, max=80)])
    password = PasswordField('Mot de passe', validators=[DataRequired(), Length(min=1, max=200)])

class AppointmentForm(FlaskForm):
    patient_name = StringField('Nom du patient', validators=[DataRequired(), Length(min=1, max=120)])
    date = StringField('Date (ISO)', validators=[DataRequired()])  # on peut valider le format plus tard
    note = TextAreaField('Note')
