from datetime import datetime
from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    first_name = db.Column(db.String(64), nullable=True)
    last_name = db.Column(db.String(64), nullable=True)
    role = db.Column(db.String(20), default='farmer')  # 'farmer', 'agronomist', or 'admin'
    date_joined = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    farm_data = db.relationship('FarmData', backref='owner', lazy='dynamic')
    crop_recommendations = db.relationship('CropRecommendation', backref='owner', lazy='dynamic')
    disease_detections = db.relationship('DiseaseDetection', backref='owner', lazy='dynamic')
    # We're using backref in the new models, so no need to define relationships here again
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        return self.role == 'admin'
        
    def is_farmer(self):
        return self.role == 'farmer'
        
    def is_agronomist(self):
        return self.role == 'agronomist'
    
    def __repr__(self):
        return f'<User {self.username}>'

class FarmData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    farm_name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200), nullable=True)
    size_hectares = db.Column(db.Float, nullable=True)
    soil_type = db.Column(db.String(50), nullable=True)
    avg_rainfall_mm = db.Column(db.Float, nullable=True)
    avg_temperature_c = db.Column(db.Float, nullable=True)
    current_crop = db.Column(db.String(100), nullable=True)
    date_added = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<FarmData {self.farm_name}>'

class CropRecommendation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    soil_type = db.Column(db.String(50), nullable=False)
    moisture = db.Column(db.Float, nullable=False)
    temperature = db.Column(db.Float, nullable=False)
    ph = db.Column(db.Float, nullable=False)
    recommended_crop = db.Column(db.String(100), nullable=True)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Keep these for backward compatibility, but they won't be used in the new version
    nitrogen = db.Column(db.Float, nullable=True)
    phosphorus = db.Column(db.Float, nullable=True)
    potassium = db.Column(db.Float, nullable=True)
    humidity = db.Column(db.Float, nullable=True)
    rainfall = db.Column(db.Float, nullable=True)
    
    def __repr__(self):
        return f'<CropRecommendation {self.recommended_crop}>'

class DiseaseDetection(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    plant_type = db.Column(db.String(100), nullable=False)
    image_filename = db.Column(db.String(255), nullable=True)
    detected_disease = db.Column(db.String(255), nullable=True)
    confidence = db.Column(db.Float, nullable=True)
    treatment = db.Column(db.Text, nullable=True)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<DiseaseDetection {self.detected_disease}>'

class ForumPost(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)
    upvotes = db.Column(db.Integer, default=0)
    
    # Relationships
    user = db.relationship('User', backref=db.backref('forum_posts', lazy='dynamic'))
    comments = db.relationship('ForumComment', backref='post', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<ForumPost {self.title}>'

class ForumComment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey('forum_post.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)
    upvotes = db.Column(db.Integer, default=0)
    
    # Relationship
    user = db.relationship('User', backref=db.backref('forum_comments', lazy='dynamic'))
    
    def __repr__(self):
        return f'<ForumComment {self.id}>'

class FertilizerCalculation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    land_size = db.Column(db.Float, nullable=False)  # in hectares
    crop_type = db.Column(db.String(100), nullable=False)
    nitrogen_qty = db.Column(db.Float, nullable=True)  # in kg
    phosphorus_qty = db.Column(db.Float, nullable=True)  # in kg
    potassium_qty = db.Column(db.Float, nullable=True)  # in kg
    other_nutrients = db.Column(db.Text, nullable=True)  # JSON field for additional nutrients
    recommendations = db.Column(db.Text, nullable=True)
    date_calculated = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    user = db.relationship('User', backref=db.backref('fertilizer_calculations', lazy='dynamic'))
    
    def __repr__(self):
        return f'<FertilizerCalculation for {self.crop_type}>'

class AgricultureOfficer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    designation = db.Column(db.String(100), nullable=False)
    region = db.Column(db.String(100), nullable=False)
    contact_number = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    office_address = db.Column(db.Text, nullable=True)
    
    def __repr__(self):
        return f'<AgricultureOfficer {self.name}>'

class ContactMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)  # Can be null for non-logged in users
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    date_sent = db.Column(db.DateTime, default=datetime.utcnow)
    is_resolved = db.Column(db.Boolean, default=False)
    
    # Optional relationship
    user = db.relationship('User', backref=db.backref('contact_messages', lazy='dynamic'))
    
    def __repr__(self):
        return f'<ContactMessage {self.subject}>'


class ChatConversation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=True)  # Title generated from the first message
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('chat_conversations', lazy='dynamic'))
    messages = db.relationship('ChatMessage', backref='conversation', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f"<ChatConversation {self.id}>"


class ChatMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey('chat_conversation.id'), nullable=False)
    is_user = db.Column(db.Boolean, default=True)  # True if message from user, False if from assistant
    content = db.Column(db.Text, nullable=False)
    citations = db.Column(db.Text, nullable=True)  # Stored as JSON string
    date_sent = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<ChatMessage {self.id}: {'User' if self.is_user else 'Assistant'}>"

class MarketRate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    crop_name = db.Column(db.String(100), nullable=False)
    price_per_kg = db.Column(db.Float, nullable=False)
    state = db.Column(db.String(100), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    market_name = db.Column(db.String(200), nullable=True)
    date_recorded = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<MarketRate {self.crop_name} {self.price_per_kg} {self.state}/{self.city}>'
