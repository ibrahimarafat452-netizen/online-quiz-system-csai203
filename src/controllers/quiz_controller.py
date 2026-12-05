from flask import Blueprint, render_template, request, redirect, url_for
from models import db
from models.quiz import Quiz
from controllers.auth_controller import get_current_user

quiz_bp = Blueprint('quiz', __name__)

# FR-05: View Course Quizzes
@quiz_bp.route('/course/<int:course_id>/quizzes')
def course_quizzes(course_id):
    user = get_current_user()
    if not user:
        return redirect(url_for('auth.login_page'))
    quizzes = Quiz.query.filter_by(course_id=course_id).all()
    return render_template('course_quizzes.html', course_id=course_id, quizzes=quizzes, user=user)

# FR-06: Create Quiz
@quiz_bp.route('/course/<int:course_id>/quizzes/create', methods=['POST'])
def create_quiz(course_id):
    user = get_current_user()
    if not user or user.role != 'instructor':
        return redirect(url_for('auth.login_page'))
    title = request.form.get('title', '').strip()
    time_limit = int(request.form.get('time_limit', 15))
    if title:
        new_quiz = Quiz(title=title, time_limit_minutes=time_limit, course_id=course_id)
        db.session.add(new_quiz)
        db.session.commit()
    return redirect(url_for('quiz.course_quizzes', course_id=course_id))