from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.services.auth_service import AuthService

auth_bp = Blueprint('auth', __name__)
auth_service = AuthService()

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))

        user, error = auth_service.authenticate_user(email, password)
        if user:
            login_user(user, remember=remember)
            flash(f"Welcome back, {user.name}!", "success")
            next_page = request.args.get('next')
            if next_page and next_page.startswith('/'):
                return redirect(next_page)
            return redirect(url_for('main.dashboard'))
        else:
            flash(error or "Invalid email or password.", "danger")

    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        role = request.form.get('role', 'student_teacher')
        department = request.form.get('department', '').strip()
        phone = request.form.get('phone', '').strip()

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template('auth/register.html', name=name, email=email, role=role, department=department, phone=phone)

        # Non-admin registrations only allow student_teacher or staff in self-registration
        if role not in ['student_teacher', 'staff']:
            role = 'student_teacher'

        user, error = auth_service.register_user(
            name=name,
            email=email,
            password=password,
            role=role,
            department=department,
            phone=phone
        )

        if user:
            flash("Registration successful! You may now sign in.", "success")
            return redirect(url_for('auth.login'))
        else:
            flash(error or "Registration failed.", "danger")

    return render_template('auth/register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been signed out safely.", "info")
    return redirect(url_for('auth.login'))

@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        department = request.form.get('department', '').strip()
        phone = request.form.get('phone', '').strip()
        new_password = request.form.get('new_password', '').strip()

        success, error = auth_service.update_profile(
            user=current_user,
            name=name,
            department=department,
            phone=phone,
            new_password=new_password or None
        )

        if success:
            flash("Profile updated successfully.", "success")
            return redirect(url_for('auth.profile'))
        else:
            flash(error or "Profile update failed.", "danger")

    return render_template('auth/profile.html', user=current_user)
