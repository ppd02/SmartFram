import os
import logging
import json
import traceback
from flask import render_template, flash, redirect, url_for, request, jsonify, session
from flask_login import login_user, logout_user, current_user, login_required
from admin_required import admin_required
from urllib.parse import urlparse
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import uuid

from app import app, db
from models import User, FarmData, CropRecommendation, DiseaseDetection, ForumPost, ForumComment, FertilizerCalculation, AgricultureOfficer, ContactMessage, ChatConversation, ChatMessage, MarketRate
from forms import (LoginForm, RegistrationForm, FarmDataForm, CropRecommendationForm, 
                  DiseaseDetectionForm, ProfileForm, AdminUserForm, ForumPostForm, 
                  ForumCommentForm, FertilizerCalculatorForm, ContactForm, ChatbotForm,
                  EmptyForm, MarketRatesFilterForm)
from crop_recommendation import crop_recommender
from disease_detection import disease_detector

# Home route
@app.route('/')
@app.route('/index')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('home.html')

# Authentication routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password', 'danger')
            return redirect(url_for('login'))
        
        login_user(user, remember=form.remember_me.data)
        next_page = request.args.get('next')
        if not next_page or urlparse(next_page).netloc != '':
            if user.is_admin():
                next_page = url_for('admin_dashboard')
            elif user.is_agronomist():
                next_page = url_for('agronomist_dashboard')
            else:
                next_page = url_for('dashboard')
        
        return redirect(next_page)
    
    return render_template('login.html', title='Sign In', form=form, role='any')

@app.route('/login/farmer', methods=['GET', 'POST'])
def login_farmer():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password', 'danger')
            return redirect(url_for('login_farmer'))
        
        if not user.is_farmer():
            flash('This login is only for farmers', 'danger')
            return redirect(url_for('login_farmer'))
            
        login_user(user, remember=form.remember_me.data)
        next_page = request.args.get('next')
        if not next_page or urlparse(next_page).netloc != '':
            next_page = url_for('dashboard')
        
        return redirect(next_page)
    
    return render_template('login.html', title='Farmer Login', form=form, role='farmer')

@app.route('/login/agronomist', methods=['GET', 'POST'])
def login_agronomist():
    if current_user.is_authenticated:
        return redirect(url_for('agronomist_dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password', 'danger')
            return redirect(url_for('login_agronomist'))
        
        if not user.is_agronomist():
            flash('This login is only for agronomists', 'danger')
            return redirect(url_for('login_agronomist'))
            
        login_user(user, remember=form.remember_me.data)
        next_page = request.args.get('next')
        if not next_page or urlparse(next_page).netloc != '':
            next_page = url_for('agronomist_dashboard')
        
        return redirect(next_page)
    
    return render_template('login.html', title='Agronomist Login', form=form, role='agronomist')

@app.route('/login/admin', methods=['GET', 'POST'])
def login_admin():
    if current_user.is_authenticated:
        return redirect(url_for('admin_dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password', 'danger')
            return redirect(url_for('login_admin'))
        
        if not user.is_admin():
            flash('This login is only for administrators', 'danger')
            return redirect(url_for('login_admin'))
            
        login_user(user, remember=form.remember_me.data)
        next_page = request.args.get('next')
        if not next_page or urlparse(next_page).netloc != '':
            next_page = url_for('admin_dashboard')
        
        return redirect(next_page)
    
    return render_template('login.html', title='Admin Login', form=form, role='admin')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            role=form.role.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        
        flash('Congratulations, you are now a registered user!', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', title='Register', form=form)

# Farmer Dashboard routes
@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.is_admin():
        return redirect(url_for('admin_dashboard'))
    elif current_user.is_agronomist():
        return redirect(url_for('agronomist_dashboard'))
    
    # Get user's farm data
    farm_data = FarmData.query.filter_by(user_id=current_user.id).first()
    
    # Get recent crop recommendations
    crop_recommendations = CropRecommendation.query.filter_by(user_id=current_user.id)\
        .order_by(CropRecommendation.date_created.desc()).limit(5).all()
    
    # Get recent disease detections
    disease_detections = DiseaseDetection.query.filter_by(user_id=current_user.id)\
        .order_by(DiseaseDetection.date_created.desc()).limit(5).all()
    
    # Current date and time for weather update
    current_datetime = datetime.now()
    
    return render_template('dashboard.html', 
                          title='Farmer Dashboard',
                          farm_data=farm_data,
                          crop_recommendations=crop_recommendations,
                          disease_detections=disease_detections,
                          current_datetime=current_datetime)

@app.route('/farm_data', methods=['GET', 'POST'])
@login_required
def farm_data():
    # Check if user already has farm data
    farm_data = FarmData.query.filter_by(user_id=current_user.id).first()
    
    if farm_data:
        form = FarmDataForm(obj=farm_data)
    else:
        form = FarmDataForm()
    
    if form.validate_on_submit():
        if farm_data:
            # Update existing farm data
            form.populate_obj(farm_data)
        else:
            # Create new farm data
            farm_data = FarmData(
                user_id=current_user.id,
                farm_name=form.farm_name.data,
                location=form.location.data,
                size_hectares=form.size_hectares.data,
                soil_type=form.soil_type.data,
                avg_rainfall_mm=form.avg_rainfall_mm.data,
                avg_temperature_c=form.avg_temperature_c.data,
                current_crop=form.current_crop.data
            )
            db.session.add(farm_data)
        
        db.session.commit()
        flash('Farm data saved successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('farm_data.html', title='Farm Data', form=form)

@app.route('/crop_recommendation', methods=['GET', 'POST'])
@login_required
def crop_recommendation():
    form = CropRecommendationForm()
    
    # Pre-fill the form with the last recommendation if available
    last_recommendation = CropRecommendation.query.filter_by(user_id=current_user.id)\
        .order_by(CropRecommendation.date_created.desc()).first()
    
    # Get farm data if available to prefill soil type
    farm_data = FarmData.query.filter_by(user_id=current_user.id).first()
    
    if request.method == 'GET':
        # If we have farm data, use it to prefill the form
        if farm_data and farm_data.soil_type:
            form.soil_type.data = farm_data.soil_type
        if farm_data and farm_data.avg_temperature_c:
            form.temperature.data = farm_data.avg_temperature_c
            
        # If we have last recommendation data, use it to prefill the form
        if last_recommendation:
            if last_recommendation.soil_type:
                form.soil_type.data = last_recommendation.soil_type
            if last_recommendation.moisture:
                form.moisture.data = last_recommendation.moisture
            if last_recommendation.temperature:
                form.temperature.data = last_recommendation.temperature
            if last_recommendation.ph:
                form.ph.data = last_recommendation.ph
    
    result = None
    crop_details = None
    
    if form.validate_on_submit():
        # Make prediction with new parameters
        recommended_crop, probability = crop_recommender.predict_from_soil_params(
            form.soil_type.data,
            form.moisture.data,
            form.temperature.data,
            form.ph.data
        )
        
        # Save recommendation to database
        recommendation = CropRecommendation(
            user_id=current_user.id,
            soil_type=form.soil_type.data,
            moisture=form.moisture.data,
            temperature=form.temperature.data,
            ph=form.ph.data,
            recommended_crop=recommended_crop
        )
        db.session.add(recommendation)
        db.session.commit()
        
        # Get crop details
        crop_details = crop_recommender.get_crop_details(recommended_crop)
        
        result = {
            'crop': recommended_crop,
            'probability': probability,  # The probability is already in percentage format
            'details': crop_details
        }
        
        flash(f'The recommended crop is {recommended_crop.capitalize()} with {probability}% confidence.', 'success')
    
    # Get previous recommendations
    previous_recommendations = CropRecommendation.query.filter_by(user_id=current_user.id)\
        .order_by(CropRecommendation.date_created.desc()).limit(10).all()
    
    return render_template('crop_recommendation.html', 
                          title='Crop Recommendation',
                          form=form,
                          result=result,
                          crop_details=crop_details,
                          previous_recommendations=previous_recommendations)

@app.route('/disease_detection', methods=['GET', 'POST'])
@login_required
def disease_detection():
    form = DiseaseDetectionForm()
    
    result = None
    
    if form.validate_on_submit():
        # Process the uploaded image
        if form.image.data:
            # Generate a secure filename
            image_filename = secure_filename(str(uuid.uuid4()) + '.jpg')
            
            # Make prediction
            detected_disease, confidence, treatment_info = disease_detector.predict(
                form.image.data,
                form.plant_type.data
            )
            
            # Save detection to database
            detection = DiseaseDetection(
                user_id=current_user.id,
                plant_type=form.plant_type.data,
                image_filename=image_filename,
                detected_disease=detected_disease,
                confidence=confidence,
                treatment=treatment_info.get('treatment', '')
            )
            db.session.add(detection)
            db.session.commit()
            
            result = {
                'disease': detected_disease.replace('_', ' ').title(),
                'confidence': round(confidence * 100, 2),
                'description': treatment_info.get('description', ''),
                'treatment': treatment_info.get('treatment', '')
            }
            
            flash_message = f'Detection complete: {result["disease"]} with {result["confidence"]}% confidence.'
            flash_category = 'warning' if 'healthy' not in detected_disease.lower() else 'success'
            flash(flash_message, flash_category)
    
    # Get previous detections
    previous_detections = DiseaseDetection.query.filter_by(user_id=current_user.id)\
        .order_by(DiseaseDetection.date_created.desc()).limit(10).all()
    
    return render_template('disease_detection.html',
                          title='Plant Disease Detection',
                          form=form,
                          result=result,
                          previous_detections=previous_detections)

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    form = ProfileForm(
        original_username=current_user.username,
        original_email=current_user.email
    )
    
    if request.method == 'GET':
        form.username.data = current_user.username
        form.email.data = current_user.email
        form.first_name.data = current_user.first_name
        form.last_name.data = current_user.last_name
    
    if form.validate_on_submit():
        current_user.username = form.username.data
        current_user.email = form.email.data
        current_user.first_name = form.first_name.data
        current_user.last_name = form.last_name.data
        db.session.commit()
        flash('Your profile has been updated.', 'success')
        return redirect(url_for('profile'))
    
    return render_template('profile.html', title='Profile', form=form)

# Agronomist routes
@app.route('/agronomist/dashboard')
@login_required
def agronomist_dashboard():
    if not current_user.is_agronomist():
        flash('You do not have permission to access the agronomist dashboard.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Count statistics for agronomist dashboard
    farmer_count = User.query.filter_by(role='farmer').count()
    crop_recommendation_count = CropRecommendation.query.count()
    disease_detection_count = DiseaseDetection.query.count()
    
    # Get recent crop recommendations
    recent_recommendations = CropRecommendation.query.order_by(CropRecommendation.date_created.desc()).limit(5).all()
    
    # Get recent disease detections
    recent_detections = DiseaseDetection.query.filter_by().order_by(DiseaseDetection.date_created.desc()).limit(5).all()
    
    # Get forum posts related to crop advice
    recent_posts = ForumPost.query.order_by(ForumPost.date_posted.desc()).limit(5).all()
    
    return render_template('agronomist_dashboard.html',
                          title='Agronomist Dashboard',
                          farmer_count=farmer_count,
                          crop_recommendation_count=crop_recommendation_count,
                          disease_detection_count=disease_detection_count,
                          recent_recommendations=recent_recommendations,
                          recent_detections=recent_detections,
                          recent_posts=recent_posts)

# Admin routes
@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if not current_user.is_admin():
        flash('You do not have permission to access the admin dashboard.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Count statistics for admin dashboard
    user_count = User.query.filter_by(role='farmer').count()
    farm_count = FarmData.query.count()
    recommendation_count = CropRecommendation.query.count()
    detection_count = DiseaseDetection.query.count()
    
    # Recent activity
    recent_users = User.query.order_by(User.date_joined.desc()).limit(5).all()
    recent_recommendations = CropRecommendation.query.order_by(CropRecommendation.date_created.desc()).limit(5).all()
    recent_detections = DiseaseDetection.query.order_by(DiseaseDetection.date_created.desc()).limit(5).all()
    
    return render_template('admin_dashboard.html',
                          title='Admin Dashboard',
                          user_count=user_count,
                          farm_count=farm_count,
                          recommendation_count=recommendation_count,
                          detection_count=detection_count,
                          recent_users=recent_users,
                          recent_recommendations=recent_recommendations,
                          recent_detections=recent_detections)

@app.route('/admin/users')
@login_required
def admin_users():
    if not current_user.is_admin():
        flash('You do not have permission to access the admin area.', 'danger')
        return redirect(url_for('dashboard'))
    
    users = User.query.all()
    return render_template('admin_users.html', title='User Management', users=users)

@app.route('/admin/user/<int:user_id>', methods=['GET', 'POST'])
@login_required
def admin_edit_user(user_id):
    if not current_user.is_admin():
        flash('You do not have permission to access the admin area.', 'danger')
        return redirect(url_for('dashboard'))
    
    user = User.query.get_or_404(user_id)
    form = AdminUserForm()
    
    if request.method == 'GET':
        form.username.data = user.username
        form.email.data = user.email
        form.role.data = user.role
        form.first_name.data = user.first_name
        form.last_name.data = user.last_name
    
    if form.validate_on_submit():
        # Check if username or email is already taken by another user
        if form.username.data != user.username and User.query.filter_by(username=form.username.data).first():
            flash('Username already in use.', 'danger')
            return redirect(url_for('admin_edit_user', user_id=user.id))
        
        if form.email.data != user.email and User.query.filter_by(email=form.email.data).first():
            flash('Email already in use.', 'danger')
            return redirect(url_for('admin_edit_user', user_id=user.id))
        
        user.username = form.username.data
        user.email = form.email.data
        user.role = form.role.data
        user.first_name = form.first_name.data
        user.last_name = form.last_name.data
        
        db.session.commit()
        flash('User updated successfully.', 'success')
        return redirect(url_for('admin_users'))
    
    return render_template('admin_edit_user.html', title='Edit User', form=form, user=user)

    
@app.route('/admin/reports')
@login_required
@admin_required
def admin_reports():
    from datetime import datetime
    
    current_year = datetime.now().year
    
    # Farm info counts
    user_count = User.query.filter_by(role='farmer').count()
    farm_count = FarmData.query.count()
    recommendation_count = CropRecommendation.query.count()
    detection_count = DiseaseDetection.query.count()
    
    # User registrations by month
    user_registrations = {}
    for month in range(1, 13):
        count = User.query.filter(
            db.extract('year', User.date_joined) == current_year,
            db.extract('month', User.date_joined) == month
        ).count()
        user_registrations[month] = count
    
    # Crop recommendations by month
    crop_recommendations = {}
    for month in range(1, 13):
        count = CropRecommendation.query.filter(
            db.extract('year', CropRecommendation.date_created) == current_year,
            db.extract('month', CropRecommendation.date_created) == month
        ).count()
        crop_recommendations[month] = count
    
    # Disease detections by month
    disease_detections = {}
    for month in range(1, 13):
        count = DiseaseDetection.query.filter(
            db.extract('year', DiseaseDetection.date_created) == current_year,
            db.extract('month', DiseaseDetection.date_created) == month
        ).count()
        disease_detections[month] = count
    
    # Recommended crops distribution - convert Row objects to tuples to fix JSON serialization
    crop_distribution_rows = db.session.query(
        CropRecommendation.recommended_crop,
        db.func.count(CropRecommendation.id)
    ).group_by(CropRecommendation.recommended_crop).all()
    
    # Convert each Row to a tuple for JSON serialization
    crop_distribution = [(row[0], row[1]) for row in crop_distribution_rows]
    
    return render_template('admin_reports.html',
                          title='Reports',
                          user_registrations=user_registrations,
                          crop_recommendations=crop_recommendations,
                          disease_detections=disease_detections,
                          crop_distribution=crop_distribution,
                          user_count=user_count,
                          farm_count=farm_count,
                          recommendation_count=recommendation_count,
                          detection_count=detection_count)
    # Recommended crops distribution
    crop_distribution = db.session.query(
        CropRecommendation.recommended_crop,
        db.func.count(CropRecommendation.id)
    ).group_by(CropRecommendation.recommended_crop).all()
    
    return render_template('admin_reports.html',
                          title='Reports',
                          user_registrations=user_registrations,
                          crop_recommendations=crop_recommendations,
                          disease_detections=disease_detections,
                          crop_distribution=crop_distribution)

# Community Forum routes
@app.route('/forum')
@login_required
def forum():
    posts = ForumPost.query.order_by(ForumPost.date_posted.desc()).all()
    return render_template('forum.html', title='Community Forum', posts=posts)

@app.route('/forum/post/new', methods=['GET', 'POST'])
@login_required
def new_forum_post():
    form = ForumPostForm()
    if form.validate_on_submit():
        post = ForumPost(
            title=form.title.data,
            content=form.content.data,
            user_id=current_user.id
        )
        db.session.add(post)
        db.session.commit()
        flash('Your post has been created!', 'success')
        return redirect(url_for('forum'))
    return render_template('new_forum_post.html', title='New Post', form=form, legend='New Post')

@app.route('/forum/post/<int:post_id>', methods=['GET', 'POST'])
@login_required
def forum_post(post_id):
    post = ForumPost.query.get_or_404(post_id)
    form = ForumCommentForm()
    # Create empty forms for upvote and delete actions
    upvote_form = EmptyForm()
    delete_form = EmptyForm()
    
    if form.validate_on_submit():
        comment = ForumComment(
            content=form.content.data,
            post_id=post.id,
            user_id=current_user.id
        )
        db.session.add(comment)
        db.session.commit()
        flash('Your comment has been added!', 'success')
        return redirect(url_for('forum_post', post_id=post.id))
    
    comments = ForumComment.query.filter_by(post_id=post.id).order_by(ForumComment.date_posted.asc()).all()
    return render_template('forum_post.html', 
                          title=post.title,
                          post=post,
                          form=form,
                          upvote_form=upvote_form,
                          delete_form=delete_form,
                          comments=comments)

@app.route('/forum/post/<int:post_id>/update', methods=['GET', 'POST'])
@login_required
def update_forum_post(post_id):
    post = ForumPost.query.get_or_404(post_id)
    if post.user_id != current_user.id and not current_user.is_admin():
        flash('You do not have permission to update this post.', 'danger')
        return redirect(url_for('forum_post', post_id=post.id))
    
    form = ForumPostForm()
    if form.validate_on_submit():
        post.title = form.title.data
        post.content = form.content.data
        db.session.commit()
        flash('Your post has been updated!', 'success')
        return redirect(url_for('forum_post', post_id=post.id))
    elif request.method == 'GET':
        form.title.data = post.title
        form.content.data = post.content
    
    return render_template('edit_forum_post.html', title='Update Post', form=form, legend='Update Post')

@app.route('/forum/comment/<int:comment_id>/delete', methods=['POST'])
@login_required
def delete_comment(comment_id):
    comment = ForumComment.query.get_or_404(comment_id)
    if comment.user_id != current_user.id and not current_user.is_admin():
        flash('You do not have permission to delete this comment.', 'danger')
        return redirect(url_for('forum_post', post_id=comment.post_id))
    
    post_id = comment.post_id
    db.session.delete(comment)
    db.session.commit()
    flash('Your comment has been deleted!', 'success')
    return redirect(url_for('forum_post', post_id=post_id))

@app.route('/forum/post/<int:post_id>/upvote', methods=['POST'])
@login_required
def upvote_forum_post(post_id):
    post = ForumPost.query.get_or_404(post_id)
    post.upvotes += 1
    db.session.commit()
    flash('Post upvoted!', 'success')
    return redirect(url_for('forum_post', post_id=post.id))

@app.route('/forum/comment/<int:comment_id>/upvote', methods=['POST'])
@login_required
def upvote_comment(comment_id):
    comment = ForumComment.query.get_or_404(comment_id)
    comment.upvotes += 1
    db.session.commit()
    flash('Comment upvoted!', 'success')
    return redirect(url_for('forum_post', post_id=comment.post_id))

# Fertilizer Calculator routes
@app.route('/fertilizer_calculator', methods=['GET', 'POST'])
@login_required
def fertilizer_calculator():
    form = FertilizerCalculatorForm()
    
    # Pre-fill the form with farm data if available
    farm_data = FarmData.query.filter_by(user_id=current_user.id).first()
    if request.method == 'GET' and farm_data:
        if farm_data.size_hectares:
            form.land_size.data = farm_data.size_hectares
        if farm_data.soil_type:
            form.soil_type.data = farm_data.soil_type
        if farm_data.current_crop:
            # Try to match the current crop with the available options
            for crop_option in form.crop_type.choices:
                if crop_option[0] and farm_data.current_crop.lower() in crop_option[1].lower():
                    form.crop_type.data = crop_option[0]
                    break
    
    result = None
    if form.validate_on_submit():
        # Calculate fertilizer recommendations based on crop type, land size, and soil type
        # This would be a simplified calculation, in a real app you'd use a more sophisticated model
        nitrogen, phosphorus, potassium = calculate_npk_requirements(
            form.crop_type.data,
            form.land_size.data,
            form.soil_type.data,
            form.current_nutrient_level.data
        )
        
        # Generate recommendations
        recommendations = generate_fertilizer_recommendations(
            form.crop_type.data,
            form.soil_type.data,
            nitrogen, phosphorus, potassium
        )
        
        # Save calculation to database
        fertilizer_calc = FertilizerCalculation(
            user_id=current_user.id,
            land_size=form.land_size.data,
            crop_type=form.crop_type.data,
            nitrogen_qty=nitrogen,
            phosphorus_qty=phosphorus,
            potassium_qty=potassium,
            recommendations=recommendations
        )
        db.session.add(fertilizer_calc)
        db.session.commit()
        
        result = {
            'nitrogen': nitrogen,
            'phosphorus': phosphorus,
            'potassium': potassium,
            'recommendations': recommendations
        }
        
        flash('Fertilizer calculation completed!', 'success')
    
    # Get previous calculations
    previous_calculations = FertilizerCalculation.query.filter_by(user_id=current_user.id)\
        .order_by(FertilizerCalculation.date_calculated.desc()).limit(5).all()
    
    return render_template('fertilizer_calculator.html',
                          title='Fertilizer Calculator',
                          form=form,
                          result=result,
                          previous_calculations=previous_calculations)

# Contact Page routes
@app.route('/contact', methods=['GET', 'POST'])
def contact():
    form = ContactForm()
    if current_user.is_authenticated:
        # Pre-fill form with user data if logged in
        if request.method == 'GET':
            form.name.data = f"{current_user.first_name} {current_user.last_name}".strip()
            form.email.data = current_user.email
    
    if form.validate_on_submit():
        # Save message to database
        message = ContactMessage(
            name=form.name.data,
            email=form.email.data,
            subject=form.subject.data,
            message=form.message.data
        )
        if current_user.is_authenticated:
            message.user_id = current_user.id
        
        db.session.add(message)
        db.session.commit()
        
        # Send email notification (would connect to SendGrid here)
        # send_email_notification(message)
        
        flash('Your message has been sent. We will get back to you soon!', 'success')
        return redirect(url_for('contact'))
    
    # Get agriculture officers for directory
    officers = AgricultureOfficer.query.all()
    
    return render_template('contact.html',
                          title='Contact Us',
                          form=form,
                          officers=officers)

@app.route('/chatbot', methods=['GET', 'POST'])
def chatbot():
    form = ChatbotForm()
    
    # Get or create active conversation
    active_conversation = None
    chat_history = []
    
    if current_user.is_authenticated:
        # Try to get the most recent conversation for this user
        active_conversation = ChatConversation.query.filter_by(user_id=current_user.id)\
            .order_by(ChatConversation.date_created.desc()).first()
            
        # If no conversation exists, create one
        if not active_conversation:
            active_conversation = ChatConversation(user_id=current_user.id)
            db.session.add(active_conversation)
            db.session.commit()
        
        # Load message history
        chat_history = ChatMessage.query.filter_by(conversation_id=active_conversation.id)\
            .order_by(ChatMessage.date_sent.asc()).all()
    
    if form.validate_on_submit():
        user_message = form.message.data
        
        # If user is not logged in, we'll just process the message without storing history
        if current_user.is_authenticated:
            # Save user message to database
            user_chat_message = ChatMessage(
                conversation_id=active_conversation.id,
                is_user=True,
                content=user_message
            )
            db.session.add(user_chat_message)
            db.session.commit()
            
            # Update conversation title if this is the first message
            if len(chat_history) == 0:
                title = user_message[:50] + ('...' if len(user_message) > 50 else '')
                active_conversation.title = title
                db.session.commit()
        
        # Make API request to Perplexity
        try:
            from perplexity_api import perplexity_client, validate_api_key
            import logging
            
            # Check if API key is available and valid
            is_valid_key, validation_message = validate_api_key()
            
            if not os.environ.get("PERPLEXITY_API_KEY") or not is_valid_key:
                logging.error(f"PERPLEXITY_API_KEY issue: {validation_message}")
                
                if not os.environ.get("PERPLEXITY_API_KEY"):
                    flash('The Perplexity API key is missing. Please contact the administrator.', 'danger')
                    error_content = "I'm sorry, the AI chatbot service is currently unavailable (missing API key). Please try again later."
                else:
                    flash(f'The Perplexity API key is invalid: {validation_message}. Please contact the administrator.', 'danger')
                    error_content = f"I'm sorry, the AI chatbot service is currently unavailable (invalid API key). Please try again later."
                
                # Create error message in database if user is authenticated
                if current_user.is_authenticated:
                    error_message = ChatMessage(
                        conversation_id=active_conversation.id,
                        is_user=False,
                        content=error_content
                    )
                    db.session.add(error_message)
                    db.session.commit()
                    
                    # Reload chat history
                    chat_history = ChatMessage.query.filter_by(conversation_id=active_conversation.id)\
                        .order_by(ChatMessage.date_sent.asc()).all()
                else:
                    # For non-logged in users
                    chat_history = [
                        {"is_user": True, "content": user_message},
                        {"is_user": False, "content": error_content}
                    ]
                return render_template('chatbot.html', title='Smart Farming Chatbot', form=form, chat_history=chat_history)
            
            # Log the request
            logging.info(f"Sending request to Perplexity API: {user_message[:50]}...")
            
            # Make the API request
            api_response = perplexity_client.generate_farming_response(user_message)
            
            # Check if the response contains an error
            if "error" in api_response:
                logging.error(f"Perplexity API error: {api_response['error']}")
                
                # Extract appropriate error message
                extracted_response = perplexity_client.extract_response_content(api_response)
                assistant_message = extracted_response["content"]
                citations = []
                
                # If this is a key validation error, ask the admin to update the key
                if "unauthorized" in api_response["error"].lower() or "invalid api key" in api_response["error"].lower():
                    flash("The Perplexity API key appears to be invalid. Please contact the administrator to update it.", "danger")
            else:
                logging.info("Received successful response from Perplexity API")
                
                # Extract content from successful response
                extracted_response = perplexity_client.extract_response_content(api_response)
                assistant_message = extracted_response["content"]
                citations = extracted_response.get("citations", [])
            
            # Save assistant response to database if user is logged in
            if current_user.is_authenticated:
                assistant_chat_message = ChatMessage(
                    conversation_id=active_conversation.id,
                    is_user=False,
                    content=assistant_message,
                    citations=json.dumps(citations) if citations else None
                )
                db.session.add(assistant_chat_message)
                db.session.commit()
                
                # Reload chat history
                chat_history = ChatMessage.query.filter_by(conversation_id=active_conversation.id)\
                    .order_by(ChatMessage.date_sent.asc()).all()
            else:
                # For non-logged in users, we'll pass the messages directly to the template
                chat_history = [
                    {"is_user": True, "content": user_message},
                    {"is_user": False, "content": assistant_message}
                ]
        except Exception as e:
            # Handle errors gracefully
            logging.error(f"Perplexity API error: {str(e)}")
            error_traceback = traceback.format_exc()
            logging.error(f"Traceback: {error_traceback}")
            flash('Sorry, there was an error processing your request. Please try again later.', 'danger')
            
            # Create a generic error response if API call fails
            error_content = "I'm sorry, I encountered an error while processing your request. Please try again later."
            
            if current_user.is_authenticated:
                error_message = ChatMessage(
                    conversation_id=active_conversation.id,
                    is_user=False,
                    content=error_content
                )
                db.session.add(error_message)
                db.session.commit()
                
                # Reload chat history
                chat_history = ChatMessage.query.filter_by(conversation_id=active_conversation.id)\
                    .order_by(ChatMessage.date_sent.asc()).all()
            else:
                # For non-logged in users
                chat_history = [
                    {"is_user": True, "content": user_message},
                    {"is_user": False, "content": error_content}
                ]
    
    return render_template('chatbot.html',
                          title='Smart Farming Chatbot',
                          form=form,
                          chat_history=chat_history)

# Helper functions for fertilizer calculator
def calculate_npk_requirements(crop_type, land_size, soil_type, nutrient_level):
    """
    Calculate NPK requirements based on crop type, land size, soil type, and current nutrient level.
    Returns N, P, K values in kg.
    """
    # Base NPK values per hectare for different crops
    npk_base = {
        'rice': (100, 50, 50),
        'wheat': (120, 60, 40),
        'maize': (150, 70, 80),
        'potato': (140, 90, 120),
        'tomato': (130, 100, 140),
        'cotton': (170, 80, 70),
        'sugarcane': (250, 120, 120),
        'groundnut': (25, 75, 45),
        'soybean': (20, 60, 40),
        'sunflower': (80, 40, 40),
        'coffee': (200, 150, 150),
        'tea': (180, 60, 100),
        'other': (100, 60, 60)
    }
    
    # Soil type adjustment factors
    soil_factors = {
        'sandy': (1.2, 1.1, 1.3),  # Sandy soils often need more nutrients
        'loamy': (1.0, 1.0, 1.0),  # Loamy soils are balanced
        'clay': (0.9, 1.1, 0.8),   # Clay soils retain K better but may need more P
        'peaty': (0.7, 1.2, 1.1),  # Peaty soils are often rich in N but need P and K
        'chalky': (1.1, 1.2, 1.1), # Chalky soils may need more of everything
        'silty': (1.0, 1.1, 1.0)   # Silty soils are generally good
    }
    
    # Nutrient level adjustment
    nutrient_factors = {
        'low': (1.3, 1.3, 1.3),     # Low nutrient levels need more fertilizer
        'medium': (1.0, 1.0, 1.0),  # Medium levels need standard amounts
        'high': (0.7, 0.7, 0.7)     # High levels need less fertilizer
    }
    
    # Get base values for the crop
    base_n, base_p, base_k = npk_base.get(crop_type, npk_base['other'])
    
    # Apply soil type adjustment
    soil_n, soil_p, soil_k = soil_factors.get(soil_type, soil_factors['loamy'])
    
    # Apply nutrient level adjustment
    nutr_n, nutr_p, nutr_k = nutrient_factors.get(nutrient_level, nutrient_factors['medium'])
    
    # Calculate final values per hectare
    n_per_ha = base_n * soil_n * nutr_n
    p_per_ha = base_p * soil_p * nutr_p
    k_per_ha = base_k * soil_k * nutr_k
    
    # Scale by land size
    n_total = round(n_per_ha * land_size, 2)
    p_total = round(p_per_ha * land_size, 2)
    k_total = round(k_per_ha * land_size, 2)
    
    return n_total, p_total, k_total

def generate_fertilizer_recommendations(crop_type, soil_type, n, p, k):
    """
    Generate text recommendations based on NPK values and crop/soil type.
    """
    crop_names = {
        'rice': 'Rice',
        'wheat': 'Wheat',
        'maize': 'Maize/Corn',
        'potato': 'Potato',
        'tomato': 'Tomato',
        'cotton': 'Cotton',
        'sugarcane': 'Sugarcane',
        'groundnut': 'Groundnut',
        'soybean': 'Soybean',
        'sunflower': 'Sunflower',
        'coffee': 'Coffee',
        'tea': 'Tea',
        'other': 'your crop'
    }
    
    crop_name = crop_names.get(crop_type, 'your crop')
    
    # Common fertilizer compounds and their NPK ratios
    fertilizers = {
        'Urea': (46, 0, 0),
        'DAP (Diammonium Phosphate)': (18, 46, 0),
        'MOP (Muriate of Potash)': (0, 0, 60),
        'NPK 15-15-15': (15, 15, 15),
        'NPK 20-10-10': (20, 10, 10),
        'Ammonium Sulfate': (21, 0, 0),
        'Single Super Phosphate': (0, 16, 0)
    }
    
    # Calculate recommended fertilizer quantities
    recommendations = f"Fertilizer Recommendations for {crop_name} on {soil_type.capitalize()} soil:\n\n"
    recommendations += f"Required nutrients: {n} kg Nitrogen (N), {p} kg Phosphorus (P), {k} kg Potassium (K)\n\n"
    recommendations += "Recommended fertilizer application:\n"
    
    # Suggest a combination of fertilizers to meet the NPK requirements
    if crop_type in ['rice', 'wheat', 'maize']:
        recommendations += f"1. Apply {round(n * 2.17, 1)} kg Urea in split doses (basal and top dressing)\n"
        recommendations += f"2. Apply {round(p * 6.25, 1)} kg Single Super Phosphate before sowing\n"
        recommendations += f"3. Apply {round(k * 1.67, 1)} kg Muriate of Potash before sowing\n"
    elif crop_type in ['potato', 'tomato']:
        recommendations += f"1. Apply {round(n/20 * 100, 1)} kg NPK 20-10-10 as basal dose\n"
        recommendations += f"2. Apply {round((p - (n/20 * 10)) * 6.25, 1)} kg Single Super Phosphate as supplement\n"
        recommendations += f"3. Apply {round((k - (n/20 * 10)) * 1.67, 1)} kg Muriate of Potash as supplement\n"
        recommendations += "4. Apply remaining nitrogen as top dressing after 30 days\n"
    else:
        recommendations += f"1. Apply {round(n/15 * 100, 1)} kg NPK 15-15-15 as balanced fertilizer\n"
        recommendations += f"2. Apply {round((n - (n/15 * 15)) * 2.17, 1)} kg Urea as supplement\n"
        recommendations += f"3. Apply {round((p - (n/15 * 15)) * 6.25, 1)} kg Single Super Phosphate as supplement\n"
        recommendations += f"4. Apply {round((k - (n/15 * 15)) * 1.67, 1)} kg Muriate of Potash as supplement\n"
    
    # Add timing recommendations
    recommendations += "\nApplication timing:\n"
    recommendations += "- Apply phosphorus and potassium fertilizers at the time of soil preparation\n"
    recommendations += "- Apply 50-60% of nitrogen at sowing time\n"
    recommendations += "- Apply remaining nitrogen in 2-3 split doses at critical growth stages\n"
    
    # Add soil-specific advice
    if soil_type == 'sandy':
        recommendations += "\nFor sandy soil: Apply fertilizers in more frequent but smaller doses to prevent leaching\n"
    elif soil_type == 'clay':
        recommendations += "\nFor clay soil: Ensure good drainage and consider deep placement of fertilizers\n"
    elif soil_type == 'acidic':
        recommendations += "\nConsider adding lime to raise soil pH for better nutrient availability\n"
    
    return recommendations

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('error.html', error_code=404, error_message='Page not found'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('error.html', error_code=500, error_message='Internal server error'), 500

# Market Rates routes
@app.route('/market-rates', methods=['GET', 'POST'])
@login_required
def market_rates():
    from models import MarketRate
    from forms import MarketRatesFilterForm
    
    form = MarketRatesFilterForm()
    
    # Base query
    query = MarketRate.query
    
    # Apply filters if form was submitted
    if form.validate_on_submit():
        # Filter by crop type
        if form.crop_type.data != 'all':
            query = query.filter(MarketRate.crop_name == form.crop_type.data)
        
        # Filter by state
        if form.state.data != 'all':
            query = query.filter(MarketRate.state == form.state.data)
        
        # Filter by city
        if form.city.data and form.city.data != 'all':
            query = query.filter(MarketRate.city == form.city.data)
        
        # Filter by time period
        days = int(form.time_period.data)
        date_filter = datetime.utcnow() - timedelta(days=days)
        query = query.filter(MarketRate.date_recorded >= date_filter)
    
    # Default time filter (30 days) if not submitted
    else:
        date_filter = datetime.utcnow() - timedelta(days=30)
        query = query.filter(MarketRate.date_recorded >= date_filter)
        form.time_period.data = '30'
    
    # Get the market rates
    market_rates = query.order_by(MarketRate.date_recorded.desc()).all()
    
    # Get unique states and crops for filtering and chart data
    all_states = db.session.query(MarketRate.state).distinct().all()
    all_crops = db.session.query(MarketRate.crop_name).distinct().all()
    
    # Prepare chart data - prices over time for selected crop
    chart_data = {}
    if form.crop_type.data and form.crop_type.data != 'all':
        # Get all records for the selected crop within the time range
        crop_prices = db.session.query(
            MarketRate.date_recorded.cast(db.Date).label('date'),
            db.func.avg(MarketRate.price_per_kg).label('avg_price')
        ).filter(
            MarketRate.crop_name == form.crop_type.data,
            MarketRate.date_recorded >= date_filter
        ).group_by(
            MarketRate.date_recorded.cast(db.Date)
        ).order_by(
            MarketRate.date_recorded.cast(db.Date)
        ).all()
        
        chart_data = {
            'labels': [price.date.strftime('%Y-%m-%d') for price in crop_prices],
            'prices': [float(price.avg_price) for price in crop_prices]
        }
    
    # If there's no market rate data, we'll add some sample data
    if not market_rates:
        import random
        
        # List of crops, states, and cities for sample data
        crops = ['rice', 'wheat', 'maize', 'potato', 'tomato', 'onion', 'garlic']
        states = ['karnataka', 'maharashtra', 'punjab', 'uttar_pradesh', 'haryana']
        cities = {
            'karnataka': ['Bangalore', 'Mysore', 'Hubli'],
            'maharashtra': ['Mumbai', 'Pune', 'Nagpur'],
            'punjab': ['Amritsar', 'Ludhiana', 'Jalandhar'],
            'uttar_pradesh': ['Lucknow', 'Kanpur', 'Varanasi'],
            'haryana': ['Gurgaon', 'Faridabad', 'Panipat']
        }
        markets = {
            'karnataka': ['KR Market', 'APMC Mysore', 'Hubli Farmers Market'],
            'maharashtra': ['Crawford Market', 'Pune Market Yard', 'Nagpur APMC'],
            'punjab': ['Amritsar Grain Market', 'Ludhiana Mandi', 'Jalandhar Vegetable Market'],
            'uttar_pradesh': ['Lucknow Mandi', 'Kanpur Farm Market', 'Varanasi Vegetable Market'],
            'haryana': ['Gurgaon Vegetable Market', 'Faridabad Mandi', 'Panipat Grain Market']
        }
        
        # Base prices for different crops
        base_prices = {
            'rice': 35.0,
            'wheat': 25.0,
            'maize': 20.0,
            'potato': 15.0,
            'tomato': 30.0,
            'onion': 25.0,
            'garlic': 120.0
        }
        
        # Generate sample data for the last 90 days
        for crop in crops:
            for state in states:
                # Select random cities from this state
                state_cities = cities[state]
                state_markets = markets[state]
                
                for i in range(90):
                    # Date for this entry
                    date_recorded = datetime.utcnow() - timedelta(days=i)
                    
                    # Random city and market for this state
                    city_idx = random.randint(0, len(state_cities) - 1)
                    city = state_cities[city_idx]
                    market = state_markets[city_idx]
                    
                    # Calculate price with some randomness and a trend
                    # Prices tend to increase slightly over time (older data has lower prices)
                    base_price = base_prices[crop]
                    price_trend = 1.0 + (i * 0.002)  # Slight increasing trend
                    price_variation = random.uniform(0.85, 1.15)  # 15% random variation
                    price = base_price * price_variation / price_trend
                    
                    # Create MarketRate object
                    market_rate = MarketRate(
                        crop_name=crop,
                        price_per_kg=round(price, 2),
                        state=state,
                        city=city,
                        market_name=market,
                        date_recorded=date_recorded
                    )
                    db.session.add(market_rate)
        
        db.session.commit()
        flash('Sample market rate data has been generated for demonstration purposes.', 'info')
        
        # Reload the market rates after generating sample data
        market_rates = query.order_by(MarketRate.date_recorded.desc()).all()
        
        # Refresh chart data
        if form.crop_type.data and form.crop_type.data != 'all':
            crop_prices = db.session.query(
                MarketRate.date_recorded.cast(db.Date).label('date'),
                db.func.avg(MarketRate.price_per_kg).label('avg_price')
            ).filter(
                MarketRate.crop_name == form.crop_type.data,
                MarketRate.date_recorded >= date_filter
            ).group_by(
                MarketRate.date_recorded.cast(db.Date)
            ).order_by(
                MarketRate.date_recorded.cast(db.Date)
            ).all()
            
            chart_data = {
                'labels': [price.date.strftime('%Y-%m-%d') for price in crop_prices],
                'prices': [float(price.avg_price) for price in crop_prices]
            }
    
    return render_template('market_rates.html',
                          title='Market Rates',
                          form=form,
                          market_rates=market_rates,
                          chart_data=chart_data,
                          all_states=all_states,
                          all_crops=all_crops)
