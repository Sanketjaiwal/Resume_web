import os
import json
import logging
import secrets
from datetime import datetime, timedelta
# from io import BytesIO
# from xhtml2pdf import pisa
from flask import Flask, render_template, request, send_file, redirect, url_for, flash, send_from_directory, abort, jsonify
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from flask_mail import Mail, Message
import sqlite3
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.secret_key = os.getenv('SECRET_KEY', 'fallback-secret-key')
    app.config['UPLOAD_FOLDER'] = 'static/uploads'
    app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}
    app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024  # 2MB limit
    app.config['DATABASE'] = 'instance/site.db'
    
    # Email Configuration
    app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
    app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS', 'true').lower() == 'true'
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
    app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER')
    
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Initialize extensions
    mail = Mail(app)
    login_manager = LoginManager(app)
    login_manager.login_view = 'login'

    # Database functions
    def get_db():
        db = sqlite3.connect(app.config['DATABASE'])
        db.row_factory = sqlite3.Row
        return db

    def close_db(e=None):
        db = getattr(app, '_database', None)
        if db is not None:
            db.close()

    def init_db():
        with app.app_context():
            db = get_db()
            cursor = db.cursor()
            
            # Create users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create resumes table with all required columns
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS resumes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    template_id TEXT DEFAULT 'classic',
                    name TEXT,
                    email TEXT,
                    phone TEXT,
                    linkedin TEXT,
                    summary TEXT,
                    experiences TEXT,
                    education TEXT,
                    skills TEXT,
                    image_path TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')
            
            db.commit()

    # User class for Flask-Login
    class User(UserMixin):
        def __init__(self, id, name, email, password, created_at=None):
            self.id = id
            self.name = name
            self.email = email
            self.password = password
            self.created_at = created_at or datetime.now()

        @staticmethod
        def get(user_id):
            db = get_db()
            user = db.execute(
                'SELECT * FROM users WHERE id = ?', (user_id,)
            ).fetchone()
            if user:
                return User(
                    id=user['id'],
                    name=user['name'],
                    email=user['email'],
                    password=user['password'],
                    created_at=datetime.strptime(user['created_at'], '%Y-%m-%d %H:%M:%S') if isinstance(user['created_at'], str) else user['created_at']
                )
            return None

    @login_manager.user_loader
    def load_user(user_id):
        return User.get(user_id)

    # Helper functions
    def allowed_file(filename):
        return '.' in filename and \
            filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

    def send_contact_email(name, email, subject, message):
        try:
            msg = Message(
                subject=f"New Contact Form Submission: {subject}",
                recipients=[app.config['MAIL_DEFAULT_SENDER']],
                sender=email,
                body=f"Name: {name}\nEmail: {email}\nSubject: {subject}\nMessage: {message}"
            )
            mail.send(msg)
            logger.info(f"Email sent successfully to {app.config['MAIL_DEFAULT_SENDER']}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}", exc_info=True)
            return False

    # Routes
    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/about')
    def about():
        return render_template('about.html')

    @app.route('/contact', methods=['GET', 'POST'])
    def contact():
        if request.method == 'POST':
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            subject = request.form.get('subject', 'General Inquiry').strip()
            message = request.form.get('message', '').strip()
            
            if not all([name, email, message]):
                flash('Please fill in all required fields', 'danger')
            elif not '@' in email:
                flash('Please enter a valid email address', 'danger')
            else:
                if send_contact_email(name, email, subject, message):
                    flash('Thank you for your message! We will get back to you soon.', 'success')
                else:
                    flash('Failed to send your message. Please try again later.', 'danger')
            
            return redirect(url_for('contact'))
        
        return render_template('contact.html')
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('profile'))
        
        if request.method == 'POST':
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '').strip()
            
            if not email or not password:
                flash('Please fill in all fields', 'danger')
                return render_template('login.html')
            
            db = get_db()
            user = db.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
            
            if user and check_password_hash(user['password'], password):
                user_obj = User(id=user['id'], name=user['name'], email=user['email'], password=user['password'])
                login_user(user_obj)
                
                # Send login notification email
                try:
                    msg = Message("Successful Login - Resume Builder",
                                recipients=[user['email']])
                    msg.body = f"Hello {user['name']},\n\nYou successfully logged in to your Resume Builder account at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}."
                    mail.send(msg)
                except Exception as e:
                    app.logger.error(f"Failed to send login email: {str(e)}")
                
                next_page = request.args.get('next')
                return redirect(next_page or url_for('profile'))
            
            flash('Invalid email or password', 'danger')
        return render_template('login.html')

    @app.route('/signup', methods=['GET', 'POST'])
    def signup():
        if current_user.is_authenticated:
            return redirect(url_for('profile'))
        
        if request.method == 'POST':
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '').strip()
            confirm_password = request.form.get('confirm-password', '').strip()
            
            if not all([name, email, password, confirm_password]):
                flash('Please fill in all fields', 'danger')
                return redirect(url_for('signup'))
            
            if password != confirm_password:
                flash('Passwords do not match', 'danger')
                return redirect(url_for('signup'))
            
            if len(password) < 8:
                flash('Password must be at least 8 characters', 'danger')
                return redirect(url_for('signup'))
            
            db = get_db()
            try:
                hashed_password = generate_password_hash(password)
                db.execute('INSERT INTO users (name, email, password) VALUES (?, ?, ?)',
                        (name, email, hashed_password))
                db.commit()
                
                # Send account creation email
                try:
                    msg = Message("Your Account Has Been Created",
                                recipients=[email])
                    msg.body = f"""
                    Hello {name},
                    
                    Your account has been successfully created!
                    
                    Account Details:
                    - Username/Email: {email}
                    - Password: {password}
                    
                    Please keep this information secure.
                    
                    You can now login at: {url_for('login', _external=True)}
                    
                    Thank you,
                    The Resume Builder Team
                    """
                    mail.send(msg)
                except Exception as e:
                    app.logger.error(f"Failed to send account creation email: {str(e)}")
                    flash('Account created, but email notification failed', 'warning')
                
                flash('Account created successfully! Please log in.', 'success')
                return redirect(url_for('login'))
            except sqlite3.IntegrityError:
                flash('Email already exists', 'danger')
        
        return render_template('signup.html')
    
    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('You have been logged out', 'info')
        return redirect(url_for('index'))
    from io import BytesIO


    # @app.route('/generate_pdf', methods=['POST'])
    # def generate_pdf():
    #     try:
    #         data = request.get_json()
            
    #         # Render the HTML template with resume data
    #         html = render_template(
    #             'resume_pdf.html',
    #             personal_info=data.get('personal_info', {}),
    #             experiences=data.get('experiences', []),
    #             education=data.get('education', []),
    #             skills=data.get('skills', [])
    #         )
            
    #         # Create PDF in memory
    #         pdf_buffer = BytesIO()
    #         pisa.CreatePDF(html, dest=pdf_buffer)
            
    #         # Return the PDF file
    #         pdf_buffer.seek(0)
    #         return send_file(
    #             pdf_buffer,
    #             as_attachment=True,
    #             download_name='resume.pdf',
    #             mimetype='application/pdf'
    #         )
            
    #     except Exception as e:
    #         return jsonify({'error': str(e)}), 500

    @app.route('/preview_html', methods=['POST'])
    def preview_html():
        data = request.get_json()
        return render_template('resume_pdf.html', **data)
    

    @app.route('/profile')
    @login_required
    def profile():
        db = get_db()
        resumes = db.execute(
            'SELECT * FROM resumes WHERE user_id = ?', 
            (current_user.id,)
        ).fetchall()
        
        # Convert the query results to dictionaries and format dates
        formatted_resumes = []
        for resume in resumes:
            resume_dict = dict(resume)
            # Convert created_at to datetime object if it's a string
            if isinstance(resume_dict['created_at'], str):
                resume_dict['created_at'] = datetime.strptime(resume_dict['created_at'], '%Y-%m-%d %H:%M:%S')
            formatted_resumes.append(resume_dict)
        
        return render_template('profile.html', resumes=formatted_resumes)
    
    @app.route('/update_profile', methods=['POST'])
    @login_required
    def update_profile():
        new_name = request.form.get('name', '').strip()
        if not new_name:
            flash('Name cannot be empty', 'danger')
            return redirect(url_for('profile'))
        
        db = get_db()
        db.execute('UPDATE users SET name = ? WHERE id = ?',
                (new_name, current_user.id))
        db.commit()
        flash('Profile updated successfully', 'success')
        return redirect(url_for('profile'))

    @app.route('/change_password', methods=['POST'])
    @login_required
    def change_password():
        current_password = request.form.get('current_password', '').strip()
        new_password = request.form.get('new_password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        
        if not all([current_password, new_password, confirm_password]):
            flash('Please fill in all fields', 'danger')
            return redirect(url_for('profile'))
        
        if new_password != confirm_password:
            flash('New passwords do not match', 'danger')
            return redirect(url_for('profile'))
        
        if len(new_password) < 8:
            flash('Password must be at least 8 characters', 'danger')
            return redirect(url_for('profile'))
        
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE id = ?', (current_user.id,)).fetchone()
        
        if not check_password_hash(user['password'], current_password):
            flash('Current password is incorrect', 'danger')
            return redirect(url_for('profile'))
        
        hashed_password = generate_password_hash(new_password)
        db.execute('UPDATE users SET password = ? WHERE id = ?',
                (hashed_password, current_user.id))
        db.commit()
        flash('Password changed successfully', 'success')
        return redirect(url_for('profile'))

    # @app.route('/delete_account', methods=['POST'])
    # @login_required
    # def delete_account():
    #     password = request.form.get('password', '').strip()
        
    #     db = get_db()
    #     user = db.execute('SELECT * FROM users WHERE id = ?', (current_user.id,)).fetchone()
        
    #     if not check_password_hash(user['password'], password):
    #         flash('Password is incorrect', 'danger')
    #         return redirect(url_for('profile'))
        
    #     try:
    #         # Delete user's resumes first if needed
    #         db.execute('DELETE FROM resumes WHERE user_id = ?', (current_user.id,))
    #         # Then delete the user
    #         db.execute('DELETE FROM users WHERE id = ?', (current_user.id,))
    #         db.commit()
            
    #         logout_user()
    #         flash('Your account has been deleted', 'success')
    #         return redirect(url_for('index'))
    #     except Exception as e:
    #         db.rollback()
    #         flash('Error deleting account', 'danger')
    #         return redirect(url_for('profile'))
    
    
    @app.route('/delete_account', methods=['POST'])
    @login_required
    def delete_account():
        password = request.form.get('password', '').strip()
        
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE id = ?', (current_user.id,)).fetchone()
        
        if not check_password_hash(user['password'], password):
            flash('Password is incorrect', 'danger')
            return redirect(url_for('profile'))
        
        try:
            # Send confirmation email before deletion
            try:
                msg = Message("Account Deletion Confirmation",
                            recipients=[user['email']])
                msg.body = f"""
                Dear {user['name']},
                
                We're sorry to see you go. Your account deletion request has been received.
                
                If this wasn't you, please change your password immediately.
                
                Your account and all associated data will be permanently deleted shortly.
                
                The Resume Builder Team
                """
                mail.send(msg)
            except Exception as mail_error:
                app.logger.error(f"Failed to send deletion confirmation email: {str(mail_error)}")

            # Delete user's resumes first
            db.execute('DELETE FROM resumes WHERE user_id = ?', (current_user.id,))
            # Then delete the user
            db.execute('DELETE FROM users WHERE id = ?', (current_user.id,))
            db.commit()
            
            # Send farewell email after successful deletion
            try:
                farewell_msg = Message("Goodbye from Resume Builder",
                                    recipients=[user['email']])
                farewell_msg.body = f"""
                Dear {user['name']},
                
                Your account has been successfully deleted.
                
                We're sorry to see you go. All your personal data has been permanently removed from our systems.
                
                If you ever want to come back, we'll be here to help you create beautiful resumes again.
                
                Best wishes,
                The Resume Builder Team
                """
                mail.send(farewell_msg)
            except Exception as mail_error:
                app.logger.error(f"Failed to send farewell email: {str(mail_error)}")

            logout_user()
            flash('Your account has been successfully deleted', 'success')
            return redirect(url_for('index'))
            
        except Exception as e:
            db.rollback()
            app.logger.error(f"Error deleting account: {str(e)}")
            flash('Error deleting account. Please try again later.', 'danger')
            return redirect(url_for('profile'))
    
    
    @app.route('/editor')
    @login_required
    def editor():
        template_id = request.args.get('template', 'classic')
        resume_id = request.args.get('resume_id')
        
        resume_data = None
        if resume_id:
            db = get_db()
            resume = db.execute(
                'SELECT * FROM resumes WHERE id = ? AND user_id = ?',
                (resume_id, current_user.id)
            ).fetchone()
            
            if resume:
                resume_data = {
                    'resume_id': resume['id'],
                    'template_id': resume['template_id'],
                    'personal_info': {
                        'name': resume['name'],
                        'email': resume['email'],
                        'phone': resume['phone'],
                        'linkedin': resume['linkedin'],
                        'summary': resume['summary']
                    },
                    'experiences': json.loads(resume['experiences']) if resume['experiences'] else [],
                    'education': json.loads(resume['education']) if resume['education'] else [],
                    'skills': json.loads(resume['skills']) if resume['skills'] else [],
                    'image_path': resume['image_path']
                }
            else:
                flash('Resume not found', 'danger')
                return redirect(url_for('profile'))
        
        return render_template('editor.html', 
                            template_id=template_id, 
                            content=resume_data,
                            image_path=resume_data['image_path'] if resume_data and resume_data['image_path'] else None)
        
    @app.route('/save_resume', methods=['POST'])
    @login_required
    def save_resume():
        try:
            # Handle file upload
            image_path = None
            if 'resume_image' in request.files:
                file = request.files['resume_image']
                if file and file.filename != '' and allowed_file(file.filename):
                    filename = secure_filename(f"{current_user.id}_{datetime.now().timestamp()}.{file.filename.rsplit('.', 1)[1].lower()}")
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    image_path = filename

            # Get form data
            data = json.loads(request.form.get('data', '{}'))
            resume_id = request.form.get('resume_id')

            db = get_db()
            
            if resume_id:
                # Update existing resume
                old_resume = db.execute(
                    'SELECT image_path FROM resumes WHERE id = ? AND user_id = ?',
                    (resume_id, current_user.id)
                ).fetchone()
                
                db.execute('''
                    UPDATE resumes SET
                        name = ?, email = ?, phone = ?, linkedin = ?, summary = ?,
                        experiences = ?, education = ?, skills = ?, image_path = ?,
                        template_id = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ? AND user_id = ?
                    ''',
                    (
                        data.get('name'),
                        data.get('email'),
                        data.get('phone'),
                        data.get('linkedin'),
                        data.get('summary'),
                        json.dumps(data.get('experiences', [])),
                        json.dumps(data.get('education', [])),
                        json.dumps(data.get('skills', [])),
                        image_path or (old_resume['image_path'] if old_resume else None),
                        data.get('template_id', 'classic'),
                        resume_id,
                        current_user.id
                    )
                )
                
                # Delete old image if new one was uploaded
                if image_path and old_resume and old_resume['image_path']:
                    try:
                        os.remove(os.path.join(app.config['UPLOAD_FOLDER'], old_resume['image_path']))
                    except OSError as e:
                        app.logger.error(f"Error deleting old image: {str(e)}")
            else:
                # Create new resume
                cursor = db.execute('''
                    INSERT INTO resumes 
                    (user_id, template_id, name, email, phone, linkedin, summary, 
                    experiences, education, skills, image_path) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''',
                    (
                        current_user.id,
                        data.get('template_id', 'classic'),
                        data.get('name'),
                        data.get('email'),
                        data.get('phone'),
                        data.get('linkedin'),
                        data.get('summary'),
                        json.dumps(data.get('experiences', [])),
                        json.dumps(data.get('education', [])),
                        json.dumps(data.get('skills', [])),
                        image_path
                    )
                )
                resume_id = cursor.lastrowid
            
            db.commit()
            return jsonify({
                'success': True,
                'message': 'Resume saved successfully',
                'resume_id': resume_id,
                'image_path': image_path
            })
        
        except Exception as e:
            app.logger.error(f"Error saving resume: {str(e)}", exc_info=True)
            if image_path:  # Clean up if save failed
                try:
                    os.remove(os.path.join(app.config['UPLOAD_FOLDER'], image_path))
                except OSError:
                    pass
            return jsonify({
                'success': False,
                'message': 'Error saving resume. Please try again.'
            }), 500
    @app.route('/templates')
    @login_required
    def templates():
        return render_template('templates.html')
    
    @app.route('/preview/<int:resume_id>')
    @login_required
    def preview(resume_id):
        db = get_db()
        resume = db.execute(
            'SELECT * FROM resumes WHERE id = ? AND user_id = ?',
            (resume_id, current_user.id)
        ).fetchone()
        
        if not resume:
            abort(404)
        
        resume_data = {
            'name': resume['name'],
            'email': resume['email'],
            'phone': resume['phone'],
            'linkedin': resume['linkedin'],
            'summary': resume['summary'],
            'experiences': json.loads(resume['experiences']) if resume['experiences'] else [],
            'education': json.loads(resume['education']) if resume['education'] else [],
            'skills': json.loads(resume['skills']) if resume['skills'] else [],
            'image_path': resume['image_path'],
            'template_id': resume['template_id']
        }
        
        return render_template(f"resume_preview_{resume['template_id']}.html", resume=resume_data)

    @app.route('/download_resume/<int:resume_id>')
    @login_required
    def download_resume(resume_id):
        try:
            db = get_db()
            resume = db.execute(
                'SELECT image_path FROM resumes WHERE id = ? AND user_id = ?',
                (resume_id, current_user.id)
            ).fetchone()
            
            if resume and resume['image_path']:
                return send_from_directory(
                    app.config['UPLOAD_FOLDER'],
                    resume['image_path'],
                    as_attachment=True,
                    mimetype='image/jpeg'
                )
            return redirect(url_for('profile'))  # Silent fail
        except:
            return redirect(url_for('profile'))  # Silent fail
       
       
        
    @app.route('/forgot_password', methods=['GET', 'POST'])
    def forgot_password():
        if request.method == 'POST':
            email = request.form.get('email', '').strip()
            
            # Validate email format
            if not email or '@' not in email:
                flash('Please enter a valid email address', 'danger')
                return redirect(url_for('forgot_password'))
            
            try:
                db = get_db()
                user = db.execute(
                    'SELECT id, email FROM users WHERE email = ?', 
                    (email,)
                ).fetchone()
                
                if user:
                    # Generate reset token (valid for 1 hour)
                    reset_token = secrets.token_urlsafe(32)
                    expiry_time = datetime.now() + timedelta(hours=1)
                    
                    # Debug print
                    app.logger.info(f"Attempting to update user {user['id']} with reset token")
                    
                    # Update user with reset token
                    try:
                        db.execute(
                            '''UPDATE users 
                            SET reset_token = ?, reset_token_expiry = ? 
                            WHERE id = ?''',
                            (reset_token, expiry_time, user['id'])
                        )
                        db.commit()
                        app.logger.info("Database update successful")
                    except sqlite3.Error as e:
                        app.logger.error(f"Database error: {str(e)}")
                        flash('Database error. Please try again.', 'danger')
                        return redirect(url_for('forgot_password'))
                    
                    # Send reset email
                    reset_link = url_for('reset_password', token=reset_token, _external=True)
                    app.logger.info(f"Generated reset link: {reset_link}")
                    
                    msg = Message(
                        subject="Password Reset Request",
                        recipients=[email],
                        body=f"""To reset your password, visit the following link:
    {reset_link}

    This link will expire in 1 hour. If you didn't request a password reset, please ignore this email.""",
                        html=f"""<p>To reset your password, click the following link:</p>
    <p><a href="{reset_link}">Reset Password</a></p>
    <p>This link will expire in 1 hour.</p>
    <p>If you didn't request a password reset, please ignore this email.</p>"""
                    )
                    
                    try:
                        mail.send(msg)
                        app.logger.info(f"Password reset email sent to {email}")
                        flash('Password reset link has been sent to your email', 'success')
                    except Exception as e:
                        app.logger.error(f"Failed to send email to {email}: {str(e)}")
                        flash('Failed to send reset email. Please try again later.', 'danger')
                
                # Always show success message to prevent email enumeration
                flash('If an account exists with this email, a reset link has been sent', 'success')
                return redirect(url_for('login'))
            
            except Exception as e:
                app.logger.error(f"Unexpected error in forgot_password: {str(e)}")
                flash('An unexpected error occurred. Please try again.', 'danger')
                return redirect(url_for('forgot_password'))
        
        return render_template('forgot_password.html')

    @app.route('/reset_password/<token>', methods=['GET', 'POST'])
    def reset_password(token):
        db = get_db()
        user = db.execute(
            'SELECT * FROM users WHERE reset_token = ? AND reset_token_expiry > ?',
            (token, datetime.now())
        ).fetchone()
        
        if not user:
            flash('Invalid or expired reset link', 'danger')
            return redirect(url_for('forgot_password'))
        
        if request.method == 'POST':
            password = request.form.get('password', '').strip()
            confirm_password = request.form.get('confirm_password', '').strip()
            
            if not password or not confirm_password:
                flash('Please fill in all fields', 'danger')
                return redirect(request.url)
            
            if password != confirm_password:
                flash('Passwords do not match', 'danger')
                return redirect(request.url)
            
            if len(password) < 8:
                flash('Password must be at least 8 characters', 'danger')
                return redirect(request.url)
            
            hashed_password = generate_password_hash(password)
            db.execute(
                'UPDATE users SET password = ?, reset_token = NULL, reset_token_expiry = NULL WHERE id = ?',
                (hashed_password, user['id'])
            )
            db.commit()
            
            flash('Your password has been reset successfully. Please log in.', 'success')
            return redirect(url_for('login'))
        
        return render_template('reset_password.html', token=token)

    @app.route('/delete_resume/<int:resume_id>', methods=['DELETE'])
    @login_required
    def delete_resume(resume_id):
        db = get_db()
        resume = db.execute(
            'SELECT image_path FROM resumes WHERE id = ? AND user_id = ?',
            (resume_id, current_user.id)
        ).fetchone()
        
        if not resume:
            return jsonify({'success': False, 'message': 'Resume not found'}), 404
        
        try:
            # Delete associated image if exists
            if resume['image_path']:
                try:
                    os.remove(os.path.join(app.config['UPLOAD_FOLDER'], resume['image_path']))
                except OSError as e:
                    logger.error(f"Error deleting image: {str(e)}")
            
            # Delete from database
            db.execute('DELETE FROM resumes WHERE id = ? AND user_id = ?', 
                      (resume_id, current_user.id))
            db.commit()
            return jsonify({'success': True, 'message': 'Resume deleted successfully'})
        except Exception as e:
            logger.error(f"Error deleting resume: {str(e)}", exc_info=True)
            return jsonify({'success': False, 'message': 'Error deleting resume'}), 500

    @app.teardown_appcontext
    def teardown_db(exception=None):
        db = getattr(app, '_database', None)
        if db is not None:
            db.close()

    return app

app = create_app()

if __name__ == '__main__':
    os.makedirs('instance', exist_ok=True)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    app.run(debug=True)