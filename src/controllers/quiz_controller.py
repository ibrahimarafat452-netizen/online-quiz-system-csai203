from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db
from models.quiz import Quiz, Question, QuestionVersion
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


# FR-06 & FR-08: Create Quiz / Setup Quiz Details
@quiz_bp.route('/course/<int:course_id>/quizzes/create', methods=['POST'])
def create_quiz(course_id):
    user = get_current_user()
    if not user or user.role != 'instructor':
        return redirect(url_for('auth.login_page'))

    title = request.form.get('title', '').strip()
    instructions = request.form.get('instructions', '').strip()
    time_limit = int(request.form.get('time_limit', 15))
    publish_requested = request.form.get('publish') == 'on'

    if title:
        new_quiz = Quiz(
            title=title,
            instructions=instructions,
            time_limit_minutes=time_limit,
            is_published=False,
            course_id=course_id
        )
        db.session.add(new_quiz)
        db.session.commit()

        if publish_requested and len(new_quiz.questions) == 0:
            flash('Quiz saved as draft: add at least one question before publishing.', 'warning')
        elif publish_requested:
            new_quiz.is_published = True
            db.session.commit()

    return redirect(url_for('quiz.course_quizzes', course_id=course_id))


# FR-08: Update Quiz Setup & Publish State
@quiz_bp.route('/course/<int:course_id>/quiz/<int:quiz_id>/setup', methods=['POST'])
def setup_quiz(course_id, quiz_id):
    user = get_current_user()
    if not user or user.role != 'instructor':
        return redirect(url_for('auth.login_page'))

    quiz = Quiz.query.filter_by(id=quiz_id, course_id=course_id).first_or_404()
    title = request.form.get('title', quiz.title).strip()
    instructions = request.form.get('instructions', quiz.instructions).strip()
    time_limit = int(request.form.get('time_limit', quiz.time_limit_minutes))
    want_publish = request.form.get('is_published') == '1'

    if title:
        quiz.title = title
    quiz.instructions = instructions
    quiz.time_limit_minutes = time_limit

    if want_publish:
        if len(quiz.questions) == 0:
            quiz.is_published = False
            flash('Cannot publish a quiz with no questions. Saved as draft.', 'warning')
        else:
            quiz.is_published = True
            flash('Quiz published successfully.', 'success')
    else:
        quiz.is_published = False
        flash('Quiz saved as draft.', 'info')

    db.session.commit()
    return redirect(url_for('quiz.course_quizzes', course_id=course_id))


# FR-08: Add Question with Points to Quiz
@quiz_bp.route('/course/<int:course_id>/quiz/<int:quiz_id>/question/add', methods=['POST'])
def add_question(course_id, quiz_id):
    user = get_current_user()
    if not user or user.role != 'instructor':
        return redirect(url_for('auth.login_page'))

    Quiz.query.filter_by(id=quiz_id, course_id=course_id).first_or_404()
    question_text = request.form.get('question_text', '').strip()
    option_a = request.form.get('option_a', '').strip()
    option_b = request.form.get('option_b', '').strip()
    option_c = request.form.get('option_c', '').strip()
    option_d = request.form.get('option_d', '').strip()
    correct_option = request.form.get('correct_option', 'A').strip()
    points = max(1, int(request.form.get('points', 1)))

    if question_text and option_a and option_b:
        q = Question(
            quiz_id=quiz_id,
            question_text=question_text,
            option_a=option_a,
            option_b=option_b,
            option_c=option_c or None,
            option_d=option_d or None,
            correct_option=correct_option,
            points=points,
            version=1
        )
        db.session.add(q)
        db.session.commit()
        flash('Question added.', 'success')

    return redirect(url_for('quiz.course_quizzes', course_id=course_id))


# FR-07: Edit Question & Preserve Previous Version
@quiz_bp.route('/course/<int:course_id>/quiz/<int:quiz_id>/question/<int:question_id>/edit', methods=['POST'])
def edit_question(course_id, quiz_id, question_id):
    user = get_current_user()
    if not user or user.role != 'instructor':
        return redirect(url_for('auth.login_page'))

    Quiz.query.filter_by(id=quiz_id, course_id=course_id).first_or_404()
    q = Question.query.filter_by(id=question_id, quiz_id=quiz_id).first_or_404()

    snapshot = QuestionVersion(
        question_id=q.id,
        version_number=q.version,
        question_text=q.question_text,
        option_a=q.option_a,
        option_b=q.option_b,
        option_c=q.option_c,
        option_d=q.option_d,
        correct_option=q.correct_option,
        points=q.points
    )
    db.session.add(snapshot)

    q.question_text = request.form.get('question_text', q.question_text).strip() or q.question_text
    q.option_a = request.form.get('option_a', q.option_a).strip() or q.option_a
    q.option_b = request.form.get('option_b', q.option_b).strip() or q.option_b
    q.option_c = request.form.get('option_c', q.option_c or '').strip() or None
    q.option_d = request.form.get('option_d', q.option_d or '').strip() or None
    q.correct_option = request.form.get('correct_option', q.correct_option).strip() or q.correct_option
    q.points = max(1, int(request.form.get('points', q.points)))
    q.version = (q.version or 1) + 1

    db.session.commit()
    flash(f'Question updated to v{q.version}; previous version preserved.', 'success')
    return redirect(url_for('quiz.course_quizzes', course_id=course_id))
