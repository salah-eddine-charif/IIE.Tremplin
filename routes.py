import os
import uuid
import logging
from datetime import datetime
from functools import wraps

from flask import render_template, request, flash, redirect, url_for, send_from_directory, abort, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename

from app import app, db
from models import User, Formation, Enrollment, CourseFile, Payment, BlogPost, Message, ContactMessage

ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'ppt', 'pptx', 'xls', 'xlsx', 'png', 'jpg', 'jpeg', 'zip'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


# ─── Seed Data ───────────────────────────────────────────────────────────────

def seed_formations():
    if Formation.query.count() == 0:
        formations = [
            Formation(
                title="Soutien Scolaire - Collège",
                slug="soutien-college",
                category="college",
                description="Programme complet de soutien scolaire pour les élèves du collège. Nous couvrons toutes les matières principales : mathématiques, physique-chimie, sciences naturelles, français et arabe.",
                objectives="Renforcer les bases fondamentales\nAméliorer les résultats scolaires\nDévelopper la méthodologie de travail\nPréparer le passage au lycée",
                program="Mathématiques : Algèbre, Géométrie, Statistiques\nPhysique-Chimie : Mécanique, Électricité, Chimie\nSciences Naturelles : Biologie, Géologie\nLangues : Français, Arabe, Anglais",
                level_required="Élèves de la 1ère à la 3ème année collège",
                duration="Année scolaire complète",
                price=300,
                is_active=True
            ),
            Formation(
                title="2ème Bac - Sciences Mathématiques",
                slug="2bac-sciences-maths",
                category="lycee",
                description="Préparation intensive au Baccalauréat Sciences Mathématiques. Cours approfondis, exercices corrigés, examens blancs et méthodologie de résolution.",
                objectives="Maîtriser le programme de 2ème Bac SM\nPréparer efficacement l'examen national\nAtteindre l'excellence en mathématiques et physique\nDévelopper la rigueur scientifique",
                program="Mathématiques : Analyse, Algèbre, Géométrie dans l'espace\nPhysique : Mécanique, Électricité, Optique, Ondes\nChimie : Chimie organique, Cinétique, Équilibres\nSciences de l'Ingénieur",
                level_required="Élèves de 2ème Bac Sciences Mathématiques",
                duration="Année scolaire + Stage intensif",
                price=500,
                is_active=True
            ),
            Formation(
                title="2ème Bac - Sciences Physiques",
                slug="2bac-sciences-physiques",
                category="lycee",
                description="Programme complet de préparation au Baccalauréat Sciences Physiques. Accent sur la physique-chimie et les mathématiques avec des séances de travaux pratiques.",
                objectives="Exceller en physique-chimie\nMaîtriser les mathématiques du programme\nRéussir l'examen national avec mention\nAcquérir une méthodologie scientifique solide",
                program="Physique : Mécanique newtonienne, Électromagnétisme, Optique\nChimie : Réactions acido-basiques, Oxydoréduction, Organique\nMathématiques : Suites, Fonctions, Intégrales, Probabilités\nSVT : Immunologie, Génétique, Géologie",
                level_required="Élèves de 2ème Bac Sciences Physiques",
                duration="Année scolaire + Stage intensif",
                price=450,
                is_active=True
            ),
            Formation(
                title="Soutien Universitaire",
                slug="soutien-universitaire",
                category="universitaire",
                description="Accompagnement personnalisé pour les étudiants universitaires. Cours de soutien en mathématiques, physique, informatique et autres matières selon les filières.",
                objectives="Réussir les examens universitaires\nComprendre les concepts avancés\nPréparer les concours d'accès\nDévelopper l'autonomie académique",
                program="Analyse Mathématique : Suites, Séries, Intégrales\nAlgèbre Linéaire : Espaces vectoriels, Matrices\nPhysique Générale : Mécanique, Thermodynamique\nInformatique : Algorithmique, Programmation",
                level_required="Étudiants universitaires (Licence, DUT, BTS)",
                duration="Semestre ou année complète",
                price=400,
                is_active=True
            ),
            Formation(
                title="Développement Web Full Stack",
                slug="developpement-web-fullstack",
                category="informatique",
                description="Formation complète en développement web moderne. Apprenez à créer des applications web professionnelles de A à Z avec les technologies les plus demandées sur le marché.",
                objectives="Maîtriser HTML, CSS, JavaScript\nDévelopper avec React et Node.js\nCréer des bases de données et APIs\nDéployer des applications en production",
                program="Frontend : HTML5, CSS3, JavaScript ES6+, React.js\nBackend : Node.js, Express, Python, Flask/Django\nBases de données : MySQL, PostgreSQL, MongoDB\nDevOps : Git, Docker, Déploiement Cloud",
                level_required="Débutants acceptés - Passion pour la technologie",
                duration="6 mois (240 heures)",
                price=3500,
                is_active=True
            ),
            Formation(
                title="Python & Automatisation",
                slug="python-automatisation",
                category="informatique",
                description="Maîtrisez Python, le langage de programmation le plus polyvalent. De l'automatisation des tâches au développement d'applications, devenez un développeur Python compétent.",
                objectives="Maîtriser les fondamentaux de Python\nAutomatiser des tâches répétitives\nCréer des scripts et applications\nTravailler avec des APIs et bases de données",
                program="Fondamentaux : Variables, Boucles, Fonctions, POO\nBibliothèques : Pandas, NumPy, Requests, Selenium\nAutomatisation : Scripts, Web Scraping, Bots\nProjets pratiques : Applications réelles",
                level_required="Aucun prérequis technique",
                duration="3 mois (120 heures)",
                price=2500,
                is_active=True
            ),
            Formation(
                title="Data Science & Intelligence Artificielle",
                slug="data-science-ia",
                category="datascience",
                description="Plongez dans le monde de la Data Science et de l'IA. Apprenez à analyser des données, créer des modèles de Machine Learning et comprendre les fondements de l'intelligence artificielle.",
                objectives="Maîtriser l'analyse de données avec Python\nCréer des modèles de Machine Learning\nComprendre le Deep Learning\nRéaliser des projets Data Science complets",
                program="Python pour la Data : Pandas, NumPy, Matplotlib\nMachine Learning : Scikit-learn, Régression, Classification\nDeep Learning : TensorFlow, Keras, Réseaux de neurones\nProjets : NLP, Computer Vision, Recommandation",
                level_required="Bases en programmation Python recommandées",
                duration="6 mois (240 heures)",
                price=4000,
                is_active=True
            ),
        ]
        db.session.add_all(formations)
        db.session.commit()
        logging.info("Seed formations created successfully")


def seed_blog():
    if BlogPost.query.count() == 0:
        posts = [
            BlogPost(
                title="Comment réussir son Baccalauréat : Guide complet",
                slug="reussir-baccalaureat-guide",
                content="""<p>Le Baccalauréat est une étape cruciale dans le parcours scolaire de chaque élève. Voici nos conseils pour maximiser vos chances de réussite.</p>
<h3>1. Planifiez votre révision</h3>
<p>Commencez vos révisions au moins 3 mois avant l'examen. Créez un planning réaliste qui couvre toutes les matières.</p>
<h3>2. Comprenez plutôt que mémorisez</h3>
<p>La compréhension profonde des concepts est plus efficace que la mémorisation pure. Essayez d'expliquer les concepts à quelqu'un d'autre.</p>
<h3>3. Pratiquez avec les examens nationaux</h3>
<p>Les annales des examens nationaux sont votre meilleur outil de préparation. Faites-les en conditions réelles.</p>
<h3>4. Prenez soin de votre santé</h3>
<p>Un bon sommeil, une alimentation équilibrée et de l'exercice physique sont essentiels pour maintenir votre concentration.</p>""",
                excerpt="Découvrez nos conseils pratiques pour réussir votre Baccalauréat avec brio. Planification, méthodologie et bien-être.",
                category="examens",
                is_published=True,
                published_at=datetime.utcnow()
            ),
            BlogPost(
                title="L'orientation après le Bac : Quelles filières choisir ?",
                slug="orientation-apres-bac",
                content="""<p>Après le Baccalauréat, de nombreuses portes s'ouvrent. Voici un guide pour vous aider à faire le bon choix.</p>
<h3>Les Classes Préparatoires (CPGE)</h3>
<p>Pour les élèves ambitieux qui visent les grandes écoles d'ingénieurs ou de commerce. Exigeant mais très formateur.</p>
<h3>L'Université</h3>
<p>Offre une grande variété de filières : sciences, lettres, droit, économie, médecine. Accessible et flexible.</p>
<h3>Les Écoles d'Ingénieurs post-Bac</h3>
<p>ENSA, ENSAM, EMI... Des formations d'excellence accessibles directement après le Bac sur concours.</p>
<h3>Les Formations Professionnelles</h3>
<p>BTS, DUT, Licences professionnelles : des formations courtes et orientées vers l'emploi.</p>""",
                excerpt="Guide complet sur les différentes filières d'études supérieures au Maroc après le Baccalauréat.",
                category="orientation",
                is_published=True,
                published_at=datetime.utcnow()
            ),
            BlogPost(
                title="Pourquoi apprendre la programmation en 2025 ?",
                slug="apprendre-programmation-2025",
                content="""<p>La programmation est devenue une compétence essentielle dans le monde moderne. Voici pourquoi vous devriez l'apprendre.</p>
<h3>Un marché de l'emploi en pleine expansion</h3>
<p>Le secteur IT au Maroc connaît une croissance exceptionnelle. Les développeurs sont très demandés et bien rémunérés.</p>
<h3>Développez votre pensée logique</h3>
<p>La programmation améliore votre capacité à résoudre des problèmes complexes de manière structurée.</p>
<h3>Créez vos propres projets</h3>
<p>Avec la programmation, vous pouvez transformer vos idées en applications, sites web ou outils utiles.</p>
<h3>L'IA et le futur</h3>
<p>Comprendre la programmation vous prépare à travailler avec l'intelligence artificielle et les technologies du futur.</p>""",
                excerpt="Découvrez pourquoi la programmation est la compétence la plus importante à acquérir aujourd'hui.",
                category="informatique",
                is_published=True,
                published_at=datetime.utcnow()
            ),
            BlogPost(
                title="5 méthodes de travail efficaces pour les étudiants",
                slug="methodes-travail-efficaces",
                content="""<p>Travailler dur ne suffit pas, il faut travailler intelligemment. Voici 5 méthodes prouvées scientifiquement.</p>
<h3>1. La technique Pomodoro</h3>
<p>Travaillez 25 minutes, puis prenez 5 minutes de pause. Après 4 cycles, prenez une pause plus longue de 15-30 minutes.</p>
<h3>2. La répétition espacée</h3>
<p>Révisez vos cours à intervalles croissants : 1 jour, 3 jours, 1 semaine, 2 semaines, 1 mois.</p>
<h3>3. L'apprentissage actif</h3>
<p>Ne vous contentez pas de lire. Résumez, questionnez, enseignez à d'autres, faites des exercices.</p>
<h3>4. Les cartes mentales</h3>
<p>Organisez visuellement vos connaissances pour mieux comprendre les liens entre les concepts.</p>
<h3>5. L'environnement d'étude</h3>
<p>Choisissez un endroit calme, bien éclairé, sans distractions. Votre téléphone doit être en mode silencieux.</p>""",
                excerpt="Découvrez 5 techniques d'apprentissage scientifiquement prouvées pour améliorer vos résultats.",
                category="methodes",
                is_published=True,
                published_at=datetime.utcnow()
            ),
        ]
        db.session.add_all(posts)
        db.session.commit()
        logging.info("Seed blog posts created successfully")


with app.app_context():
    seed_formations()
    seed_blog()


# ─── Context Processors ─────────────────────────────────────────────────────

@app.context_processor
def inject_globals():
    unread_count = 0
    if current_user.is_authenticated:
        unread_count = Message.query.filter_by(receiver_id=current_user.id, is_read=False).count()
    return dict(
        unread_messages=unread_count,
        current_year=datetime.utcnow().year
    )


# ─── Error Handlers ─────────────────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return render_template('errors/404.html'), 404


@app.errorhandler(403)
def forbidden(e):
    return render_template('errors/403.html'), 403


@app.errorhandler(500)
def server_error(e):
    return render_template('errors/500.html'), 500


# ═══════════════════════════════════════════════════════════════════════════════
# PUBLIC ROUTES
# ═══════════════════════════════════════════════════════════════════════════════

@app.route('/')
def index():
    formations = Formation.query.filter_by(is_active=True).limit(6).all()
    posts = BlogPost.query.filter_by(is_published=True).order_by(BlogPost.published_at.desc()).limit(3).all()
    return render_template('index.html', formations=formations, posts=posts)


@app.route('/formations')
def formations():
    category = request.args.get('category', 'all')
    if category and category != 'all':
        formations_list = Formation.query.filter_by(is_active=True, category=category).all()
    else:
        formations_list = Formation.query.filter_by(is_active=True).all()
    return render_template('formations.html', formations=formations_list, current_category=category)


@app.route('/formation/<slug>')
def formation_detail(slug):
    formation = Formation.query.filter_by(slug=slug).first_or_404()
    return render_template('formation_detail.html', formation=formation)


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            phone = request.form.get('phone', '').strip()
            subject = request.form.get('subject', '').strip()
            message = request.form.get('message', '').strip()

            if not all([name, email, subject, message]):
                flash('Tous les champs obligatoires doivent être remplis.', 'error')
                return render_template('contact.html')

            contact_msg = ContactMessage(
                name=name, email=email, phone=phone if phone else None,
                subject=subject, message=message
            )
            db.session.add(contact_msg)
            db.session.commit()
            flash('Votre message a été envoyé avec succès ! Nous vous répondrons rapidement.', 'success')
            return redirect(url_for('contact'))
        except Exception as e:
            logging.error(f'Error saving contact message: {e}')
            flash("Une erreur est survenue. Veuillez réessayer.", 'error')
    return render_template('contact.html')


@app.route('/blog')
def blog():
    page = request.args.get('page', 1, type=int)
    category = request.args.get('category', '')
    query = BlogPost.query.filter_by(is_published=True)
    if category:
        query = query.filter_by(category=category)
    posts = query.order_by(BlogPost.published_at.desc()).paginate(page=page, per_page=6, error_out=False)
    return render_template('blog.html', posts=posts, current_category=category)


@app.route('/blog/<slug>')
def blog_detail(slug):
    post = BlogPost.query.filter_by(slug=slug, is_published=True).first_or_404()
    post.views += 1
    db.session.commit()
    recent_posts = BlogPost.query.filter_by(is_published=True).filter(BlogPost.id != post.id).order_by(BlogPost.published_at.desc()).limit(3).all()
    return render_template('blog_detail.html', post=post, recent_posts=recent_posts)


# ═══════════════════════════════════════════════════════════════════════════════
# AUTHENTICATION
# ═══════════════════════════════════════════════════════════════════════════════

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user, remember=True)
            flash(f'Bienvenue, {user.first_name} !', 'success')
            next_page = request.args.get('next')
            if user.role == 'admin':
                return redirect(next_page or url_for('admin_dashboard'))
            return redirect(next_page or url_for('dashboard'))
        flash('Email ou mot de passe incorrect.', 'error')
    return render_template('auth/login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        if not all([first_name, last_name, email, password]):
            flash('Tous les champs obligatoires doivent être remplis.', 'error')
            return render_template('auth/register.html')

        if password != confirm:
            flash('Les mots de passe ne correspondent pas.', 'error')
            return render_template('auth/register.html')

        if len(password) < 6:
            flash('Le mot de passe doit contenir au moins 6 caractères.', 'error')
            return render_template('auth/register.html')

        if User.query.filter_by(email=email).first():
            flash('Cet email est déjà utilisé.', 'error')
            return render_template('auth/register.html')

        user = User(first_name=first_name, last_name=last_name, email=email, phone=phone or None, role='student')
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        login_user(user)
        flash('Inscription réussie ! Bienvenue sur IIE.Tremplin.', 'success')
        return redirect(url_for('dashboard'))
    return render_template('auth/register.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Vous avez été déconnecté.', 'info')
    return redirect(url_for('index'))


# ═══════════════════════════════════════════════════════════════════════════════
# STUDENT DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════

@app.route('/dashboard')
@login_required
def dashboard():
    enrollments = Enrollment.query.filter_by(student_id=current_user.id).all()
    payments = Payment.query.filter_by(student_id=current_user.id).order_by(Payment.created_at.desc()).limit(5).all()
    messages = Message.query.filter_by(receiver_id=current_user.id).order_by(Message.created_at.desc()).limit(5).all()
    return render_template('dashboard/index.html', enrollments=enrollments, payments=payments, messages=messages)


@app.route('/dashboard/courses')
@login_required
def dashboard_courses():
    enrollments = Enrollment.query.filter_by(student_id=current_user.id).all()
    available = Formation.query.filter_by(is_active=True).all()
    enrolled_ids = [e.formation_id for e in enrollments]
    return render_template('dashboard/courses.html', enrollments=enrollments, available=available, enrolled_ids=enrolled_ids)


@app.route('/dashboard/enroll/<int:formation_id>', methods=['POST'])
@login_required
def enroll(formation_id):
    formation = Formation.query.get_or_404(formation_id)
    existing = Enrollment.query.filter_by(student_id=current_user.id, formation_id=formation_id).first()
    if existing:
        flash('Vous êtes déjà inscrit à cette formation.', 'warning')
    else:
        enrollment = Enrollment(student_id=current_user.id, formation_id=formation_id, status='pending')
        db.session.add(enrollment)
        db.session.commit()
        flash(f'Demande d\'inscription à "{formation.title}" envoyée !', 'success')
    return redirect(url_for('dashboard_courses'))


@app.route('/dashboard/files')
@login_required
def dashboard_files():
    enrollments = Enrollment.query.filter_by(student_id=current_user.id, status='active').all()
    formation_ids = [e.formation_id for e in enrollments]
    files = CourseFile.query.filter(CourseFile.formation_id.in_(formation_ids)).order_by(CourseFile.created_at.desc()).all() if formation_ids else []
    return render_template('dashboard/files.html', files=files, enrollments=enrollments)


@app.route('/dashboard/download/<int:file_id>')
@login_required
def download_file(file_id):
    course_file = CourseFile.query.get_or_404(file_id)
    enrollment = Enrollment.query.filter_by(student_id=current_user.id, formation_id=course_file.formation_id, status='active').first()
    if not enrollment and current_user.role != 'admin':
        abort(403)
    return send_from_directory(app.config['UPLOAD_FOLDER'], course_file.filename, as_attachment=True, download_name=course_file.original_name)


@app.route('/dashboard/payments')
@login_required
def dashboard_payments():
    payments = Payment.query.filter_by(student_id=current_user.id).order_by(Payment.created_at.desc()).all()
    return render_template('dashboard/payments.html', payments=payments)


@app.route('/dashboard/messages')
@login_required
def dashboard_messages():
    received = Message.query.filter_by(receiver_id=current_user.id).order_by(Message.created_at.desc()).all()
    sent = Message.query.filter_by(sender_id=current_user.id).order_by(Message.created_at.desc()).all()
    return render_template('dashboard/messages.html', received=received, sent=sent)


@app.route('/dashboard/messages/send', methods=['POST'])
@login_required
def send_message():
    subject = request.form.get('subject', '').strip()
    content = request.form.get('content', '').strip()

    if not all([subject, content]):
        flash('Veuillez remplir tous les champs.', 'error')
        return redirect(url_for('dashboard_messages'))

    # Send to admin
    admin = User.query.filter_by(role='admin').first()
    if admin:
        msg = Message(sender_id=current_user.id, receiver_id=admin.id, subject=subject, content=content)
        db.session.add(msg)
        db.session.commit()
        flash('Message envoyé avec succès.', 'success')
    else:
        flash('Impossible d\'envoyer le message.', 'error')
    return redirect(url_for('dashboard_messages'))


@app.route('/dashboard/messages/read/<int:msg_id>')
@login_required
def read_message(msg_id):
    msg = Message.query.get_or_404(msg_id)
    if msg.receiver_id != current_user.id and msg.sender_id != current_user.id:
        abort(403)
    if msg.receiver_id == current_user.id:
        msg.is_read = True
        db.session.commit()
    return render_template('dashboard/message_detail.html', message=msg)


@app.route('/dashboard/profile', methods=['GET', 'POST'])
@login_required
def dashboard_profile():
    if request.method == 'POST':
        current_user.first_name = request.form.get('first_name', current_user.first_name).strip()
        current_user.last_name = request.form.get('last_name', current_user.last_name).strip()
        current_user.phone = request.form.get('phone', '').strip() or None

        new_password = request.form.get('new_password', '')
        if new_password:
            if len(new_password) < 6:
                flash('Le mot de passe doit contenir au moins 6 caractères.', 'error')
                return render_template('dashboard/profile.html')
            current_user.set_password(new_password)

        db.session.commit()
        flash('Profil mis à jour avec succès.', 'success')
        return redirect(url_for('dashboard_profile'))
    return render_template('dashboard/profile.html')


# ═══════════════════════════════════════════════════════════════════════════════
# ADMIN PANEL
# ═══════════════════════════════════════════════════════════════════════════════

@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    stats = {
        'total_students': User.query.filter_by(role='student').count(),
        'total_formations': Formation.query.count(),
        'total_enrollments': Enrollment.query.count(),
        'active_enrollments': Enrollment.query.filter_by(status='active').count(),
        'pending_enrollments': Enrollment.query.filter_by(status='pending').count(),
        'total_payments': db.session.query(db.func.coalesce(db.func.sum(Payment.amount), 0)).filter_by(status='completed').scalar(),
        'total_messages': ContactMessage.query.count(),
        'unread_messages': ContactMessage.query.filter_by(is_read=False).count(),
        'total_blog_posts': BlogPost.query.count(),
        'total_files': CourseFile.query.count(),
    }
    recent_enrollments = Enrollment.query.order_by(Enrollment.enrolled_at.desc()).limit(10).all()
    recent_contacts = ContactMessage.query.order_by(ContactMessage.created_at.desc()).limit(5).all()
    return render_template('admin/dashboard.html', stats=stats, recent_enrollments=recent_enrollments, recent_contacts=recent_contacts)


@app.route('/admin/students')
@login_required
@admin_required
def admin_students():
    students = User.query.filter_by(role='student').order_by(User.created_at.desc()).all()
    return render_template('admin/students.html', students=students)


@app.route('/admin/student/<int:student_id>')
@login_required
@admin_required
def admin_student_detail(student_id):
    student = User.query.get_or_404(student_id)
    enrollments = Enrollment.query.filter_by(student_id=student_id).all()
    payments = Payment.query.filter_by(student_id=student_id).order_by(Payment.created_at.desc()).all()
    return render_template('admin/student_detail.html', student=student, enrollments=enrollments, payments=payments)


@app.route('/admin/enrollments')
@login_required
@admin_required
def admin_enrollments():
    status_filter = request.args.get('status', '')
    query = Enrollment.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    enrollments = query.order_by(Enrollment.enrolled_at.desc()).all()
    return render_template('admin/enrollments.html', enrollments=enrollments, current_status=status_filter)


@app.route('/admin/enrollment/<int:enrollment_id>/update', methods=['POST'])
@login_required
@admin_required
def admin_update_enrollment(enrollment_id):
    enrollment = Enrollment.query.get_or_404(enrollment_id)
    new_status = request.form.get('status')
    if new_status in ['pending', 'active', 'completed', 'cancelled']:
        enrollment.status = new_status
        if new_status == 'completed':
            enrollment.completed_at = datetime.utcnow()
        grade = request.form.get('grade')
        if grade:
            try:
                enrollment.grade = float(grade)
            except ValueError:
                pass
        notes = request.form.get('notes', '').strip()
        if notes:
            enrollment.notes = notes
        db.session.commit()
        flash('Inscription mise à jour.', 'success')
    return redirect(url_for('admin_enrollments'))


@app.route('/admin/formations')
@login_required
@admin_required
def admin_formations():
    formations_list = Formation.query.order_by(Formation.created_at.desc()).all()
    return render_template('admin/formations.html', formations=formations_list)


@app.route('/admin/formations/add', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_add_formation():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        slug = request.form.get('slug', '').strip() or title.lower().replace(' ', '-').replace("'", '')
        category = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()
        objectives = request.form.get('objectives', '').strip()
        program = request.form.get('program', '').strip()
        level_required = request.form.get('level_required', '').strip()
        duration = request.form.get('duration', '').strip()
        price = request.form.get('price', 0, type=float)

        if not all([title, category, description]):
            flash('Titre, catégorie et description sont obligatoires.', 'error')
            return render_template('admin/formation_form.html', formation=None)

        formation = Formation(
            title=title, slug=slug, category=category, description=description,
            objectives=objectives, program=program, level_required=level_required,
            duration=duration, price=price
        )
        db.session.add(formation)
        db.session.commit()
        flash('Formation ajoutée avec succès.', 'success')
        return redirect(url_for('admin_formations'))
    return render_template('admin/formation_form.html', formation=None)


@app.route('/admin/formations/edit/<int:formation_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_formation(formation_id):
    formation = Formation.query.get_or_404(formation_id)
    if request.method == 'POST':
        formation.title = request.form.get('title', formation.title).strip()
        formation.category = request.form.get('category', formation.category).strip()
        formation.description = request.form.get('description', formation.description).strip()
        formation.objectives = request.form.get('objectives', '').strip()
        formation.program = request.form.get('program', '').strip()
        formation.level_required = request.form.get('level_required', '').strip()
        formation.duration = request.form.get('duration', '').strip()
        formation.price = request.form.get('price', 0, type=float)
        formation.is_active = 'is_active' in request.form
        db.session.commit()
        flash('Formation mise à jour.', 'success')
        return redirect(url_for('admin_formations'))
    return render_template('admin/formation_form.html', formation=formation)


@app.route('/admin/files')
@login_required
@admin_required
def admin_files():
    files = CourseFile.query.order_by(CourseFile.created_at.desc()).all()
    formations_list = Formation.query.filter_by(is_active=True).all()
    return render_template('admin/files.html', files=files, formations=formations_list)


@app.route('/admin/files/upload', methods=['POST'])
@login_required
@admin_required
def admin_upload_file():
    formation_id = request.form.get('formation_id', type=int)
    title = request.form.get('title', '').strip()
    file_type = request.form.get('file_type', 'course')
    description = request.form.get('description', '').strip()
    file = request.files.get('file')

    if not file or not title or not formation_id:
        flash('Tous les champs sont obligatoires.', 'error')
        return redirect(url_for('admin_files'))

    if not allowed_file(file.filename):
        flash('Type de fichier non autorisé.', 'error')
        return redirect(url_for('admin_files'))

    original_name = secure_filename(file.filename)
    ext = original_name.rsplit('.', 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

    course_file = CourseFile(
        formation_id=formation_id, title=title, description=description,
        file_type=file_type, filename=filename, original_name=original_name,
        file_size=os.path.getsize(os.path.join(app.config['UPLOAD_FOLDER'], filename)),
        uploaded_by=current_user.id
    )
    db.session.add(course_file)
    db.session.commit()
    flash('Fichier uploadé avec succès.', 'success')
    return redirect(url_for('admin_files'))


@app.route('/admin/files/delete/<int:file_id>', methods=['POST'])
@login_required
@admin_required
def admin_delete_file(file_id):
    course_file = CourseFile.query.get_or_404(file_id)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], course_file.filename)
    if os.path.exists(filepath):
        os.remove(filepath)
    db.session.delete(course_file)
    db.session.commit()
    flash('Fichier supprimé.', 'success')
    return redirect(url_for('admin_files'))


@app.route('/admin/payments')
@login_required
@admin_required
def admin_payments():
    payments = Payment.query.order_by(Payment.created_at.desc()).all()
    students = User.query.filter_by(role='student').all()
    return render_template('admin/payments.html', payments=payments, students=students)


@app.route('/admin/payments/add', methods=['POST'])
@login_required
@admin_required
def admin_add_payment():
    student_id = request.form.get('student_id', type=int)
    amount = request.form.get('amount', type=float)
    method = request.form.get('method', 'cash')
    status = request.form.get('status', 'completed')
    description = request.form.get('description', '').strip()

    if not student_id or not amount:
        flash('Étudiant et montant sont obligatoires.', 'error')
        return redirect(url_for('admin_payments'))

    payment = Payment(
        student_id=student_id, amount=amount, method=method,
        status=status, description=description,
        paid_at=datetime.utcnow() if status == 'completed' else None
    )
    db.session.add(payment)
    db.session.commit()
    flash('Paiement enregistré.', 'success')
    return redirect(url_for('admin_payments'))


@app.route('/admin/blog')
@login_required
@admin_required
def admin_blog():
    posts = BlogPost.query.order_by(BlogPost.created_at.desc()).all()
    return render_template('admin/blog.html', posts=posts)


@app.route('/admin/blog/add', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_add_blog():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        slug = request.form.get('slug', '').strip() or title.lower().replace(' ', '-').replace("'", '')
        content = request.form.get('content', '').strip()
        excerpt = request.form.get('excerpt', '').strip()
        category = request.form.get('category', '').strip()
        is_published = 'is_published' in request.form

        if not all([title, content, category]):
            flash('Titre, contenu et catégorie sont obligatoires.', 'error')
            return render_template('admin/blog_form.html', post=None)

        post = BlogPost(
            title=title, slug=slug, content=content, excerpt=excerpt,
            category=category, author_id=current_user.id, is_published=is_published,
            published_at=datetime.utcnow() if is_published else None
        )
        db.session.add(post)
        db.session.commit()
        flash('Article créé avec succès.', 'success')
        return redirect(url_for('admin_blog'))
    return render_template('admin/blog_form.html', post=None)


@app.route('/admin/blog/edit/<int:post_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_blog(post_id):
    post = BlogPost.query.get_or_404(post_id)
    if request.method == 'POST':
        post.title = request.form.get('title', post.title).strip()
        post.content = request.form.get('content', post.content).strip()
        post.excerpt = request.form.get('excerpt', '').strip()
        post.category = request.form.get('category', post.category).strip()
        was_published = post.is_published
        post.is_published = 'is_published' in request.form
        if post.is_published and not was_published:
            post.published_at = datetime.utcnow()
        db.session.commit()
        flash('Article mis à jour.', 'success')
        return redirect(url_for('admin_blog'))
    return render_template('admin/blog_form.html', post=post)


@app.route('/admin/blog/delete/<int:post_id>', methods=['POST'])
@login_required
@admin_required
def admin_delete_blog(post_id):
    post = BlogPost.query.get_or_404(post_id)
    db.session.delete(post)
    db.session.commit()
    flash('Article supprimé.', 'success')
    return redirect(url_for('admin_blog'))


@app.route('/admin/contacts')
@login_required
@admin_required
def admin_contacts():
    contacts = ContactMessage.query.order_by(ContactMessage.created_at.desc()).all()
    return render_template('admin/contacts.html', contacts=contacts)


@app.route('/admin/contacts/<int:contact_id>/read', methods=['POST'])
@login_required
@admin_required
def admin_mark_contact_read(contact_id):
    contact = ContactMessage.query.get_or_404(contact_id)
    contact.is_read = True
    db.session.commit()
    return redirect(url_for('admin_contacts'))


@app.route('/admin/messages')
@login_required
@admin_required
def admin_messages():
    received = Message.query.filter_by(receiver_id=current_user.id).order_by(Message.created_at.desc()).all()
    students = User.query.filter_by(role='student').all()
    return render_template('admin/messages.html', received=received, students=students)


@app.route('/admin/messages/send', methods=['POST'])
@login_required
@admin_required
def admin_send_message():
    receiver_id = request.form.get('receiver_id', type=int)
    subject = request.form.get('subject', '').strip()
    content = request.form.get('content', '').strip()

    if not all([receiver_id, subject, content]):
        flash('Tous les champs sont obligatoires.', 'error')
        return redirect(url_for('admin_messages'))

    msg = Message(sender_id=current_user.id, receiver_id=receiver_id, subject=subject, content=content)
    db.session.add(msg)
    db.session.commit()
    flash('Message envoyé.', 'success')
    return redirect(url_for('admin_messages'))


@app.route('/admin/messages/reply/<int:msg_id>', methods=['POST'])
@login_required
@admin_required
def admin_reply_message(msg_id):
    original = Message.query.get_or_404(msg_id)
    content = request.form.get('content', '').strip()
    if not content:
        flash('Le contenu du message est obligatoire.', 'error')
        return redirect(url_for('admin_messages'))

    reply = Message(
        sender_id=current_user.id, receiver_id=original.sender_id,
        subject=f"Re: {original.subject}", content=content
    )
    original.is_read = True
    db.session.add(reply)
    db.session.commit()
    flash('Réponse envoyée.', 'success')
    return redirect(url_for('admin_messages'))
