from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms import StringField, PasswordField, SubmitField, SelectField, FloatField, TextAreaField, BooleanField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError, NumberRange, Optional
from models import User

class EmptyForm(FlaskForm):
    """
    An empty form used for actions like upvoting, deleting, etc.
    Just contains a hidden CSRF token.
    """
    submit = SubmitField('Submit')

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=64)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=8)])
    password2 = PasswordField('Repeat Password', validators=[DataRequired(), EqualTo('password')])
    first_name = StringField('First Name', validators=[Optional(), Length(max=64)])
    last_name = StringField('Last Name', validators=[Optional(), Length(max=64)])
    role = SelectField('Register as', choices=[
        ('farmer', 'Farmer'), 
        ('agronomist', 'Agronomist'),
        ('admin', 'Government/Admin')
    ], validators=[DataRequired()])
    submit = SubmitField('Register')
    
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError('Please use a different username.')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user is not None:
            raise ValidationError('Please use a different email address.')

class FarmDataForm(FlaskForm):
    farm_name = StringField('Farm Name', validators=[DataRequired(), Length(max=100)])
    location = StringField('Location', validators=[Optional(), Length(max=200)])
    size_hectares = FloatField('Farm Size (hectares)', validators=[Optional(), NumberRange(min=0)])
    soil_type = SelectField('Soil Type', choices=[
        ('', 'Select Soil Type'),
        ('loamy', 'Loamy'),
        ('clay', 'Clay'),
        ('sandy', 'Sandy'),
        ('peaty', 'Peaty'),
        ('chalky', 'Chalky'),
        ('silty', 'Silty')
    ], validators=[Optional()])
    avg_rainfall_mm = FloatField('Average Rainfall (mm/year)', validators=[Optional(), NumberRange(min=0)])
    avg_temperature_c = FloatField('Average Temperature (°C)', validators=[Optional(), NumberRange(min=-20, max=50)])
    current_crop = StringField('Current Crop', validators=[Optional(), Length(max=100)])
    submit = SubmitField('Save Farm Data')

class CropRecommendationForm(FlaskForm):
    soil_type = SelectField('Soil Type', choices=[
        ('', 'Select Soil Type'),
        ('loamy', 'Loamy'),
        ('clay', 'Clay'),
        ('sandy', 'Sandy'),
        ('peaty', 'Peaty'),
        ('chalky', 'Chalky'),
        ('silty', 'Silty')
    ], validators=[DataRequired()])
    moisture = FloatField('Soil Moisture (%)', validators=[DataRequired(), NumberRange(min=0, max=100)])
    temperature = FloatField('Temperature (°C)', validators=[DataRequired(), NumberRange(min=5, max=45)])
    ph = FloatField('pH value', validators=[DataRequired(), NumberRange(min=3, max=10)])
    submit = SubmitField('Get Crop Recommendation')

class DiseaseDetectionForm(FlaskForm):
    plant_type = SelectField('Plant Type', choices=[
        ('', 'Select Plant Type'),
        ('apple', 'Apple'),
        ('blueberry', 'Blueberry'),
        ('cherry', 'Cherry'),
        ('corn', 'Corn'),
        ('grape', 'Grape'),
        ('peach', 'Peach'),
        ('pepper', 'Pepper'),
        ('potato', 'Potato'),
        ('strawberry', 'Strawberry'),
        ('tomato', 'Tomato')
    ], validators=[DataRequired()])
    image = FileField('Upload Plant Image', validators=[
        FileRequired(),
        FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')
    ])
    submit = SubmitField('Detect Disease')

class ProfileForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=64)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    first_name = StringField('First Name', validators=[Optional(), Length(max=64)])
    last_name = StringField('Last Name', validators=[Optional(), Length(max=64)])
    submit = SubmitField('Update Profile')
    
    def __init__(self, original_username, original_email, *args, **kwargs):
        super(ProfileForm, self).__init__(*args, **kwargs)
        self.original_username = original_username
        self.original_email = original_email
    
    def validate_username(self, username):
        if username.data != self.original_username:
            user = User.query.filter_by(username=username.data).first()
            if user is not None:
                raise ValidationError('Please use a different username.')
    
    def validate_email(self, email):
        if email.data != self.original_email:
            user = User.query.filter_by(email=email.data).first()
            if user is not None:
                raise ValidationError('Please use a different email address.')

class AdminUserForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=64)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    role = SelectField('Role', choices=[
        ('farmer', 'Farmer'), 
        ('agronomist', 'Agronomist'), 
        ('admin', 'Government/Admin')
    ], validators=[DataRequired()])
    first_name = StringField('First Name', validators=[Optional(), Length(max=64)])
    last_name = StringField('Last Name', validators=[Optional(), Length(max=64)])
    submit = SubmitField('Save User')

class ForumPostForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired(), Length(max=200)])
    content = TextAreaField('Content', validators=[DataRequired()])
    submit = SubmitField('Post')

class ForumCommentForm(FlaskForm):
    content = TextAreaField('Comment', validators=[DataRequired()])
    submit = SubmitField('Submit')

class FertilizerCalculatorForm(FlaskForm):
    land_size = FloatField('Land Size (hectares)', validators=[DataRequired(), NumberRange(min=0.01)])
    crop_type = SelectField('Crop Type', choices=[
        ('', 'Select Crop Type'),
        ('rice', 'Rice'),
        ('wheat', 'Wheat'),
        ('maize', 'Maize/Corn'),
        ('potato', 'Potato'),
        ('tomato', 'Tomato'),
        ('cotton', 'Cotton'),
        ('sugarcane', 'Sugarcane'),
        ('groundnut', 'Groundnut'),
        ('soybean', 'Soybean'),
        ('sunflower', 'Sunflower'),
        ('coffee', 'Coffee'),
        ('tea', 'Tea'),
        ('other', 'Other')
    ], validators=[DataRequired()])
    soil_type = SelectField('Soil Type', choices=[
        ('', 'Select Soil Type'),
        ('loamy', 'Loamy'),
        ('clay', 'Clay'),
        ('sandy', 'Sandy'),
        ('peaty', 'Peaty'),
        ('chalky', 'Chalky'),
        ('silty', 'Silty')
    ], validators=[DataRequired()])
    current_nutrient_level = SelectField('Current Soil Nutrient Level', choices=[
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ], validators=[DataRequired()])
    submit = SubmitField('Calculate Fertilizer')

class ContactForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone Number (optional)', validators=[Optional(), Length(max=20)])
    subject = StringField('Subject', validators=[DataRequired(), Length(max=200)])
    message = TextAreaField('Message', validators=[DataRequired()])
    submit = SubmitField('Send Message')

class ChatbotForm(FlaskForm):
    message = TextAreaField('Your Question', validators=[DataRequired()])
    submit = SubmitField('Ask')
    
class MarketRatesFilterForm(FlaskForm):
    crop_type = SelectField('Crop Type', choices=[
        ('all', 'All Crops'),
        ('rice', 'Rice'),
        ('wheat', 'Wheat'),
        ('maize', 'Maize/Corn'),
        ('potato', 'Potato'),
        ('tomato', 'Tomato'),
        ('cotton', 'Cotton'),
        ('sugarcane', 'Sugarcane'),
        ('soybean', 'Soybean'),
        ('onion', 'Onion'),
        ('garlic', 'Garlic')
    ], validators=[DataRequired()])
    
    state = SelectField('State', choices=[
        ('all', 'All States'),
        ('karnataka', 'Karnataka'),
        ('maharashtra', 'Maharashtra'),
        ('punjab', 'Punjab'),
        ('uttar_pradesh', 'Uttar Pradesh'),
        ('haryana', 'Haryana'),
        ('tamil_nadu', 'Tamil Nadu'),
        ('gujarat', 'Gujarat'),
        ('andhra_pradesh', 'Andhra Pradesh')
    ], validators=[DataRequired()])
    
    city = SelectField('City', choices=[
        ('all', 'All Cities')
    ], validators=[Optional()])
    
    time_period = SelectField('Time Period', choices=[
        ('7', 'Last 7 Days'),
        ('30', 'Last 30 Days'),
        ('90', 'Last 90 Days'),
        ('365', 'Last Year')
    ], validators=[DataRequired()])
    
    submit = SubmitField('Apply Filter')
