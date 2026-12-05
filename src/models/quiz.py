from datetime import datetime
from models import db


class Quiz(db.Model):
    __tablename__ = 'quizzes'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    instructions = db.Column(db.Text, default='')
    time_limit_minutes = db.Column(db.Integer, default=15, nullable=False)
    is_published = db.Column(db.Boolean, default=False, nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    questions = db.relationship('Question', backref='quiz', lazy=True, cascade='all, delete-orphan')
    attempts = db.relationship('QuizAttempt', backref='quiz', lazy=True, cascade='all, delete-orphan')


class Question(db.Model):
    __tablename__ = 'questions'
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(255), nullable=False)
    option_b = db.Column(db.String(255), nullable=False)
    option_c = db.Column(db.String(255), nullable=True)
    option_d = db.Column(db.String(255), nullable=True)
    correct_option = db.Column(db.String(50), nullable=False)
    points = db.Column(db.Integer, default=1, nullable=False)
    version = db.Column(db.Integer, default=1, nullable=False)

    versions = db.relationship('QuestionVersion', backref='question', lazy=True, cascade='all, delete-orphan')


class QuestionVersion(db.Model):
    __tablename__ = 'question_versions'
    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), nullable=False)
    version_number = db.Column(db.Integer, nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(255), nullable=False)
    option_b = db.Column(db.String(255), nullable=False)
    option_c = db.Column(db.String(255), nullable=True)
    option_d = db.Column(db.String(255), nullable=True)
    correct_option = db.Column(db.String(50), nullable=False)
    points = db.Column(db.Integer, default=1, nullable=False)
    saved_at = db.Column(db.DateTime, default=datetime.utcnow)

    class QuizAttempt(db.Model):
        __tablename__ = 'quiz_attempts'
        id = db.Column(db.Integer, primary_key=True)
        quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False)
        student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
        score = db.Column(db.Float, nullable=True)
        status = db.Column(db.String(50), default='In Progress')
        started_at = db.Column(db.DateTime, default=datetime.utcnow)
        submitted_at = db.Column(db.DateTime, nullable=True)