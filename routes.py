import os
import uuid
import logging
from datetime import datetime
from functools import wraps

from flask import (render_template, request, flash, redirect, url_for,
                   send_from_directory, jsonify, abort)
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename

from app import app, db
from models import (User, StudentProfile, CourseCategory, Course, Group, GroupMember,
                    Enrollment, CourseFile, Payment, BlogCategory, BlogPost,
                    InternalMessage, ContactMessage)


ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'ppt', 'pptx', 'xls', 'xlsx', 'png', 'jpg', 'jpeg', 'zip'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def admin_required(f):
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if current_user.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated


# ─── SEED DATA ────────────────────────────────────────────────────────────────

def seed_data():
    """Seed initial categories, courses, blog data and admin user."""
    if CourseCategory.query.first():
        return

    # Admin user
    admin = User(email='admin@iietremplin.ma', first_name='Admin', last_name='IIE', role='admin')
    admin.set_password('admin123')
    db.session.add(admin)

    # Course categories
    categories = [
        CourseCategory(name='Collège', slug='college', description='Soutien scolaire pour les élèves du collège (1ère, 2ème et 3ème année)', icon='graduation-cap', order=1),
        CourseCategory(name='Lycée', slug='lycee', description='Préparation au Baccalauréat — Sciences Maths, Sciences Physiques, SVT', icon='book-open', order=2),
        CourseCategory(name='Universitaire', slug='universitaire', description='Accompagnement pour les étudiants universitaires — Licence, Master, Prépas', icon='university', order=3),
        CourseCategory(name='Informatique & Développement', slug='informatique', description='Formation en programmation, développement web, mobile et logiciel', icon='code', order=4),
        CourseCategory(name='Data Science & IA', slug='data-science', description='Formation en analyse de données, Machine Learning et Intelligence Artificielle', icon='brain', order=5),
    ]
    db.session.add_all(categories)
    db.session.flush()

    # Courses
    courses = [
        # Collège
        Course(title='Mathématiques — Collège', slug='maths-college', category_id=categories[0].id,
               description='Cours de soutien en mathématiques pour tous les niveaux du collège. Renforcement des bases, exercices pratiques et préparation aux examens.',
               objectives='Maîtriser les fondamentaux des mathématiques\nAméliorer les résultats scolaires\nDévelopper la logique mathématique\nPréparer les examens régionaux',
               program='Algèbre et calcul numérique\nGéométrie dans le plan\nStatistiques et probabilités\nFonctions numériques\nExercices et examens corrigés',
               level_required='Élèves du collège', duration='Année scolaire complète', price=200),
        Course(title='Physique-Chimie — Collège', slug='physique-college', category_id=categories[0].id,
               description='Soutien en physique et chimie pour le collège. Expériences, cours théoriques et exercices d\'application.',
               objectives='Comprendre les phénomènes physiques et chimiques\nRéussir les contrôles et examens\nDévelopper l\'esprit scientifique',
               program='Mécanique\nÉlectricité\nOptique\nChimie des solutions\nExercices corrigés',
               level_required='Élèves du collège', duration='Année scolaire complète', price=200),
        Course(title='Français — Collège', slug='francais-college', category_id=categories[0].id,
               description='Amélioration du niveau en français : grammaire, conjugaison, expression écrite et orale.',
               objectives='Maîtriser la grammaire et la conjugaison\nAméliorer l\'expression écrite\nPréparer les examens de français',
               program='Grammaire et conjugaison\nExpression écrite\nCompréhension de texte\nProduction écrite\nExamens régionaux',
               level_required='Élèves du collège', duration='Année scolaire complète', price=200),

        # Lycée
        Course(title='Mathématiques — 2ème Bac SM', slug='maths-2bac-sm', category_id=categories[1].id,
               description='Préparation intensive au Baccalauréat Sciences Mathématiques. Cours approfondis, séries d\'exercices et examens nationaux corrigés.',
               objectives='Maîtriser le programme de mathématiques 2BAC SM\nObtenir une excellente note au Bac\nPréparer les concours des grandes écoles',
               program='Analyse : Suites, Limites, Continuité, Dérivabilité, Intégrales\nAlgèbre : Nombres complexes, Structures algébriques\nGéométrie dans l\'espace\nProbabilités et dénombrement\nÉquations différentielles\nExamens nationaux corrigés',
               level_required='2ème Bac Sciences Mathématiques', duration='Année scolaire', price=300),
        Course(title='Physique-Chimie — 2ème Bac SP', slug='physique-2bac-sp', category_id=categories[1].id,
               description='Cours de soutien en physique-chimie pour le Baccalauréat Sciences Physiques.',
               objectives='Maîtriser le programme de physique-chimie\nExceller aux examens nationaux\nComprendre les applications pratiques',
               program='Ondes mécaniques et lumineuses\nTransformations nucléaires\nÉlectricité : RC, RL, RLC\nMécanique newtonienne\nChimie organique et cinétique\nExamens nationaux corrigés',
               level_required='2ème Bac Sciences Physiques', duration='Année scolaire', price=300),
        Course(title='SVT — 2ème Bac SVT', slug='svt-2bac', category_id=categories[1].id,
               description='Préparation complète en Sciences de la Vie et de la Terre pour le Baccalauréat.',
               objectives='Maîtriser les concepts de SVT\nRéussir l\'examen national\nComprendre les mécanismes biologiques',
               program='Immunologie\nGénétique humaine\nGéologie\nÉcologie\nExamens nationaux corrigés',
               level_required='2ème Bac SVT', duration='Année scolaire', price=250),

        # Universitaire
        Course(title='Analyse & Algèbre — S1/S2', slug='analyse-algebre-s1s2', category_id=categories[2].id,
               description='Soutien universitaire en analyse mathématique et algèbre linéaire pour les semestres S1 et S2.',
               objectives='Réussir les modules d\'analyse et d\'algèbre\nComprendre les concepts fondamentaux\nPréparer les examens universitaires',
               program='Analyse réelle\nAlgèbre linéaire\nEspaces vectoriels\nApplications linéaires\nSéries et intégrales',
               level_required='Étudiants universitaires S1/S2', duration='Semestre', price=350),
        Course(title='Probabilités & Statistiques', slug='proba-stats', category_id=categories[2].id,
               description='Formation en probabilités et statistiques pour étudiants universitaires.',
               objectives='Maîtriser les lois de probabilité\nAnalyser des données statistiques\nPréparer les examens',
               program='Probabilités discrètes et continues\nLois classiques\nEstimation et tests\nRégression\nExercices et examens',
               level_required='Étudiants universitaires', duration='Semestre', price=350),

        # Informatique
        Course(title='Développement Web Full-Stack', slug='dev-web-fullstack', category_id=categories[3].id,
               description='Formation complète en développement web : du HTML/CSS au déploiement d\'applications modernes avec React et Node.js.',
               objectives='Maîtriser HTML, CSS, JavaScript\nCréer des applications React\nDévelopper des APIs avec Node.js/Python\nDéployer des applications web',
               program='HTML5 & CSS3 & Responsive Design\nJavaScript ES6+ & TypeScript\nReact.js & Next.js\nNode.js & Express / Python & Flask\nBases de données SQL & NoSQL\nGit, Docker & Déploiement',
               level_required='Débutant à intermédiaire', duration='6 mois', price=500),
        Course(title='Python — De Zéro à Expert', slug='python-expert', category_id=categories[3].id,
               description='Apprenez Python de A à Z : syntaxe, POO, automatisation, web scraping et développement d\'applications.',
               objectives='Maîtriser la syntaxe Python\nProgrammation orientée objet\nAutomatisation de tâches\nDéveloppement d\'applications',
               program='Bases de Python\nStructures de données\nPOO avancée\nModules et packages\nWeb scraping\nFlask & Django\nProjet final',
               level_required='Aucun prérequis', duration='4 mois', price=400),
        Course(title='Développement Mobile', slug='dev-mobile', category_id=categories[3].id,
               description='Créez des applications mobiles pour Android et iOS avec Flutter et React Native.',
               objectives='Développer des apps mobiles cross-platform\nPublier sur les stores\nMaîtriser Flutter ou React Native',
               program='Dart & Flutter\nReact Native\nUI/UX Mobile\nAPIs & Backend\nPublication sur stores\nProjet complet',
               level_required='Bases en programmation', duration='5 mois', price=500),

        # Data Science & IA
        Course(title='Data Science avec Python', slug='data-science-python', category_id=categories[4].id,
               description='Formation complète en Data Science : analyse de données, visualisation et Machine Learning avec Python.',
               objectives='Analyser et visualiser des données\nCréer des modèles de Machine Learning\nMaîtriser les outils de Data Science',
               program='Python pour la Data Science\nNumPy, Pandas, Matplotlib\nStatistiques descriptives et inférentielles\nMachine Learning avec Scikit-learn\nDeep Learning introduction\nProjets pratiques',
               level_required='Bases en Python', duration='6 mois', price=600),
        Course(title='Intelligence Artificielle', slug='intelligence-artificielle', category_id=categories[4].id,
               description='Plongez dans le monde de l\'IA : réseaux de neurones, NLP, Computer Vision et IA générative.',
               objectives='Comprendre les fondements de l\'IA\nCréer des modèles de Deep Learning\nAppliquer l\'IA à des cas réels',
               program='Fondements mathématiques\nRéseaux de neurones (CNN, RNN, Transformers)\nNLP & Traitement du langage\nComputer Vision\nIA Générative & LLMs\nProjets avancés',
               level_required='Bases en Data Science', duration='6 mois', price=700),
    ]
    db.session.add_all(courses)

    # Blog categories
    blog_cats = [
        BlogCategory(name='Orientation', slug='orientation'),
        BlogCategory(name='Méthodes de travail', slug='methodes-travail'),
        BlogCategory(name='Motivation', slug='motivation'),
        BlogCategory(name='Examens nationaux', slug='examens-nationaux'),
        BlogCategory(name='Informatique & IA', slug='informatique-ia'),
    ]
    db.session.add_all(blog_cats)
    db.session.flush()

    # Sample blog posts
    posts = [
        BlogPost(title='Comment bien préparer le Baccalauréat 2026', slug='preparer-bac-2026',
                 content="""<p>Le Baccalauréat est une étape cruciale dans le parcours scolaire. Voici nos conseils pour bien le préparer :</p>
<h3>1. Organisez votre temps</h3><p>Créez un planning de révision réaliste. Répartissez les matières sur la semaine en accordant plus de temps aux matières à fort coefficient.</p>
<h3>2. Révisez régulièrement</h3><p>Ne laissez pas tout pour la dernière minute. Des révisions régulières permettent une meilleure mémorisation.</p>
<h3>3. Faites des examens blancs</h3><p>Entraînez-vous avec les examens nationaux des années précédentes dans les conditions réelles.</p>
<h3>4. Prenez soin de vous</h3><p>Dormez suffisamment, mangez équilibré et faites du sport. Un esprit sain dans un corps sain !</p>
<h3>5. Rejoignez IIE.Tremplin</h3><p>Nos cours de soutien vous accompagnent tout au long de l'année avec des enseignants qualifiés et des méthodes éprouvées.</p>""",
                 excerpt='Découvrez nos meilleurs conseils pour réussir votre Baccalauréat 2026 avec brio.',
                 category_id=blog_cats[3].id, author_id=admin.id, is_published=True, published_at=datetime.utcnow(), views=156),
        BlogPost(title='Les métiers de l\'informatique les plus demandés en 2026', slug='metiers-informatique-2026',
                 content="""<p>Le secteur de l'informatique continue de croître au Maroc et dans le monde. Voici les métiers les plus recherchés :</p>
<h3>Développeur Full-Stack</h3><p>Capable de travailler sur le frontend et le backend, le développeur full-stack est très recherché par les entreprises.</p>
<h3>Data Scientist</h3><p>L'analyse de données est devenue essentielle. Les data scientists transforment les données en décisions stratégiques.</p>
<h3>Ingénieur IA</h3><p>Avec l'essor de l'intelligence artificielle, les ingénieurs IA sont parmi les profils les plus demandés et les mieux rémunérés.</p>
<h3>DevOps Engineer</h3><p>L'automatisation et le déploiement continu nécessitent des experts DevOps dans chaque entreprise tech.</p>
<h3>Formez-vous chez IIE.Tremplin</h3><p>Nos formations en informatique vous préparent à ces métiers d'avenir avec des projets pratiques et un accompagnement personnalisé.</p>""",
                 excerpt='Découvrez les métiers tech les plus demandés et comment vous y préparer.',
                 category_id=blog_cats[4].id, author_id=admin.id, is_published=True, published_at=datetime.utcnow(), views=203),
        BlogPost(title='5 techniques pour rester motivé pendant les révisions', slug='techniques-motivation-revisions',
                 content="""<p>Garder sa motivation pendant les longues périodes de révision peut être difficile. Voici 5 techniques efficaces :</p>
<h3>1. Fixez-vous des objectifs clairs</h3><p>Définissez des objectifs quotidiens et hebdomadaires précis et atteignables.</p>
<h3>2. La technique Pomodoro</h3><p>Travaillez 25 minutes, puis faites une pause de 5 minutes. Après 4 cycles, prenez une pause plus longue.</p>
<h3>3. Récompensez-vous</h3><p>Après chaque session de travail réussie, accordez-vous une petite récompense.</p>
<h3>4. Étudiez en groupe</h3><p>Travailler avec des camarades peut être stimulant et permet d'échanger des connaissances.</p>
<h3>5. Visualisez votre réussite</h3><p>Imaginez-vous en train de réussir vos examens. La visualisation positive booste la motivation !</p>""",
                 excerpt='Restez motivé et productif grâce à ces 5 techniques éprouvées.',
                 category_id=blog_cats[2].id, author_id=admin.id, is_published=True, published_at=datetime.utcnow(), views=89),
        BlogPost(title='Quelle filière choisir après le Bac au Maroc ?', slug='filiere-apres-bac-maroc',
                 content="""<p>Le choix de la filière après le Bac est déterminant pour votre avenir. Voici un guide complet :</p>
<h3>Classes Préparatoires (CPGE)</h3><p>Pour les meilleurs élèves qui visent les grandes écoles d'ingénieurs ou de commerce.</p>
<h3>Facultés</h3><p>Licence fondamentale ou professionnelle dans divers domaines : sciences, lettres, droit, économie.</p>
<h3>Écoles d'ingénieurs</h3><p>Accès direct après le Bac pour certaines écoles (ENSA, ENSAM, etc.).</p>
<h3>BTS et DUT</h3><p>Formations courtes et professionnalisantes de 2 ans.</p>
<h3>Informatique et Digital</h3><p>Un secteur en pleine expansion avec de nombreuses opportunités. IIE.Tremplin propose des formations adaptées !</p>""",
                 excerpt='Guide complet pour choisir votre orientation après le Baccalauréat au Maroc.',
                 category_id=blog_cats[0].id, author_id=admin.id, is_published=True, published_at=datetime.utcnow(), views=312),
    ]
    db.session.add_all(posts)

    db.session.commit()
    logging.info('Database seeded successfully.')


# ─── PUBLIC ROUTES ────────────────────────────────────────────────────────────

@app.route('/')
def index():
    courses = Course.query.filter_by(is_active=True).limit(6).all()
    categories = CourseCategory.query.order_by(CourseCategory.order).all()
    posts = BlogPost.query.filter_by(is_published=True).order_by(BlogPost.published_at.desc()).limit(3).all()
    return render_template('index.html', courses=courses, categories=categories, posts=posts)


@app.route('/formations')
def formations():
    categories = CourseCategory.query.order_by(CourseCategory.order).all()
    return render_template('formations.html', categories=categories)


@app.route('/formations/<slug>')
def formation_category(slug):
    category = CourseCategory.query.filter_by(slug=slug).first_or_404()
    courses = Course.query.filter_by(category_id=category.id, is_active=True).all()
    return render_template('formation_category.html', category=category, courses=courses)


@app.route('/formation/<slug>')
def formation_detail(slug):
    course = Course.query.filter_by(slug=slug).first_or_404()
    return render_template('formation_detail.html', course=course)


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

            msg = ContactMessage(name=name, email=email, phone=phone or None, subject=subject, message=message)
            db.session.add(msg)
            db.session.commit()
            flash('Votre message a été envoyé avec succès ! Nous vous répondrons rapidement.', 'success')
            return redirect(url_for('contact'))
        except Exception as e:
            logging.error(f'Contact error: {e}')
            flash('Erreur lors de l\'envoi. Veuillez réessayer.', 'error')
    return render_template('contact.html')


@app.route('/blog')
def blog():
    page = request.args.get('page', 1, type=int)
    cat_slug = request.args.get('category')
    query = BlogPost.query.filter_by(is_published=True)
    if cat_slug:
        cat = BlogCategory.query.filter_by(slug=cat_slug).first()
        if cat:
            query = query.filter_by(category_id=cat.id)
    posts = query.order_by(BlogPost.published_at.desc()).paginate(page=page, per_page=6, error_out=False)
    categories = BlogCategory.query.all()
    return render_template('blog.html', posts=posts, categories=categories, current_cat=cat_slug)


@app.route('/blog/<slug>')
def blog_post(slug):
    post = BlogPost.query.filter_by(slug=slug, is_published=True).first_or_404()
    post.views += 1
    db.session.commit()
    recent = BlogPost.query.filter(BlogPost.id != post.id, BlogPost.is_published == True).order_by(BlogPost.published_at.desc()).limit(3).all()
    return render_template('blog_post.html', post=post, recent=recent)


# ─── AUTHENTICATION ───────────────────────────────────────────────────────────

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            if not user.is_active:
                flash('Votre compte est désactivé. Contactez l\'administration.', 'error')
                return render_template('login.html')
            login_user(user, remember=remember)
            next_page = request.args.get('next')
            if user.role == 'admin':
                return redirect(next_page or url_for('admin_dashboard'))
            return redirect(next_page or url_for('dashboard'))
        flash('Email ou mot de passe incorrect.', 'error')
    return render_template('login.html')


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
        level = request.form.get('level', '').strip()

        if not all([first_name, last_name, email, password]):
            flash('Veuillez remplir tous les champs obligatoires.', 'error')
            return render_template('register.html')

        if password != confirm:
            flash('Les mots de passe ne correspondent pas.', 'error')
            return render_template('register.html')

        if len(password) < 6:
            flash('Le mot de passe doit contenir au moins 6 caractères.', 'error')
            return render_template('register.html')

        if User.query.filter_by(email=email).first():
            flash('Cet email est déjà utilisé.', 'error')
            return render_template('register.html')

        user = User(first_name=first_name, last_name=last_name, email=email, phone=phone or None, role='student')
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        profile = StudentProfile(user_id=user.id, level=level or None)
        db.session.add(profile)
        db.session.commit()

        login_user(user)
        flash('Inscription réussie ! Bienvenue sur IIE.Tremplin.', 'success')
        return redirect(url_for('dashboard'))

    return render_template('register.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Vous avez été déconnecté.', 'info')
    return redirect(url_for('index'))


# ─── STUDENT DASHBOARD ────────────────────────────────────────────────────────

@app.route('/dashboard')
@login_required
def dashboard():
    enrollments = Enrollment.query.filter_by(user_id=current_user.id).all()
    unread = InternalMessage.query.filter_by(receiver_id=current_user.id, is_read=False).count()
    payments = Payment.query.filter_by(user_id=current_user.id).order_by(Payment.created_at.desc()).limit(5).all()
    return render_template('dashboard/index.html', enrollments=enrollments, unread_messages=unread, payments=payments)


@app.route('/dashboard/courses')
@login_required
def dashboard_courses():
    enrollments = Enrollment.query.filter_by(user_id=current_user.id).all()
    available = Course.query.filter_by(is_active=True).all()
    enrolled_ids = [e.course_id for e in enrollments]
    return render_template('dashboard/courses.html', enrollments=enrollments, available=available, enrolled_ids=enrolled_ids)


@app.route('/dashboard/enroll/<int:course_id>', methods=['POST'])
@login_required
def dashboard_enroll(course_id):
    course = Course.query.get_or_404(course_id)
    existing = Enrollment.query.filter_by(user_id=current_user.id, course_id=course_id).first()
    if existing:
        flash('Vous êtes déjà inscrit à cette formation.', 'info')
    else:
        enrollment = Enrollment(user_id=current_user.id, course_id=course_id, status='pending')
        db.session.add(enrollment)
        db.session.commit()
        flash(f'Demande d\'inscription à "{course.title}" envoyée !', 'success')
    return redirect(url_for('dashboard_courses'))


@app.route('/dashboard/files')
@login_required
def dashboard_files():
    enrollments = Enrollment.query.filter_by(user_id=current_user.id, status='active').all()
    course_ids = [e.course_id for e in enrollments]
    files = CourseFile.query.filter(CourseFile.course_id.in_(course_ids)).order_by(CourseFile.created_at.desc()).all() if course_ids else []
    return render_template('dashboard/files.html', files=files)


@app.route('/dashboard/download/<int:file_id>')
@login_required
def dashboard_download(file_id):
    f = CourseFile.query.get_or_404(file_id)
    enrollment = Enrollment.query.filter_by(user_id=current_user.id, course_id=f.course_id, status='active').first()
    if not enrollment and current_user.role != 'admin':
        abort(403)
    return send_from_directory(app.config['UPLOAD_FOLDER'], f.filename, as_attachment=True, download_name=f.original_name)


@app.route('/dashboard/notes')
@login_required
def dashboard_notes():
    enrollments = Enrollment.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard/notes.html', enrollments=enrollments)


@app.route('/dashboard/payments')
@login_required
def dashboard_payments():
    payments = Payment.query.filter_by(user_id=current_user.id).order_by(Payment.created_at.desc()).all()
    return render_template('dashboard/payments.html', payments=payments)


@app.route('/dashboard/messages')
@login_required
def dashboard_messages():
    received = InternalMessage.query.filter_by(receiver_id=current_user.id).order_by(InternalMessage.created_at.desc()).all()
    sent = InternalMessage.query.filter_by(sender_id=current_user.id).order_by(InternalMessage.created_at.desc()).all()
    return render_template('dashboard/messages.html', received=received, sent=sent)


@app.route('/dashboard/messages/send', methods=['POST'])
@login_required
def dashboard_send_message():
    receiver_email = request.form.get('receiver_email', '').strip()
    subject = request.form.get('subject', '').strip()
    body = request.form.get('body', '').strip()

    if not all([receiver_email, body]):
        flash('Veuillez remplir tous les champs.', 'error')
        return redirect(url_for('dashboard_messages'))

    receiver = User.query.filter_by(email=receiver_email).first()
    if not receiver:
        flash('Destinataire introuvable.', 'error')
        return redirect(url_for('dashboard_messages'))

    msg = InternalMessage(sender_id=current_user.id, receiver_id=receiver.id, subject=subject, body=body)
    db.session.add(msg)
    db.session.commit()
    flash('Message envoyé !', 'success')
    return redirect(url_for('dashboard_messages'))


@app.route('/dashboard/messages/read/<int:msg_id>')
@login_required
def dashboard_read_message(msg_id):
    msg = InternalMessage.query.get_or_404(msg_id)
    if msg.receiver_id != current_user.id and msg.sender_id != current_user.id:
        abort(403)
    if msg.receiver_id == current_user.id:
        msg.is_read = True
        db.session.commit()
    return jsonify({
        'subject': msg.subject,
        'body': msg.body,
        'sender': msg.sender.full_name,
        'date': msg.created_at.strftime('%d/%m/%Y %H:%M')
    })


@app.route('/dashboard/profile', methods=['GET', 'POST'])
@login_required
def dashboard_profile():
    if request.method == 'POST':
        current_user.first_name = request.form.get('first_name', current_user.first_name).strip()
        current_user.last_name = request.form.get('last_name', current_user.last_name).strip()
        current_user.phone = request.form.get('phone', '').strip() or None

        if current_user.student_profile:
            current_user.student_profile.level = request.form.get('level', '').strip() or None
            current_user.student_profile.school = request.form.get('school', '').strip() or None
            current_user.student_profile.city = request.form.get('city', '').strip() or None
            current_user.student_profile.parent_name = request.form.get('parent_name', '').strip() or None
            current_user.student_profile.parent_phone = request.form.get('parent_phone', '').strip() or None

        new_password = request.form.get('new_password', '')
        if new_password:
            if len(new_password) < 6:
                flash('Le mot de passe doit contenir au moins 6 caractères.', 'error')
                return render_template('dashboard/profile.html')
            current_user.set_password(new_password)

        db.session.commit()
        flash('Profil mis à jour avec succès !', 'success')
        return redirect(url_for('dashboard_profile'))

    return render_template('dashboard/profile.html')


# ─── ADMIN PANEL ──────────────────────────────────────────────────────────────

@app.route('/admin')
@admin_required
def admin_dashboard():
    stats = {
        'students': User.query.filter_by(role='student').count(),
        'courses': Course.query.filter_by(is_active=True).count(),
        'enrollments': Enrollment.query.count(),
        'payments_total': db.session.query(db.func.coalesce(db.func.sum(Payment.amount), 0)).filter_by(status='completed').scalar(),
        'pending_enrollments': Enrollment.query.filter_by(status='pending').count(),
        'messages': ContactMessage.query.filter_by(is_read=False).count(),
        'blog_posts': BlogPost.query.count(),
        'groups': Group.query.filter_by(is_active=True).count(),
    }
    recent_enrollments = Enrollment.query.order_by(Enrollment.enrolled_at.desc()).limit(10).all()
    recent_payments = Payment.query.order_by(Payment.created_at.desc()).limit(10).all()
    recent_messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).limit(5).all()
    return render_template('admin/index.html', stats=stats, recent_enrollments=recent_enrollments,
                           recent_payments=recent_payments, recent_messages=recent_messages)


@app.route('/admin/students')
@admin_required
def admin_students():
    students = User.query.filter_by(role='student').order_by(User.created_at.desc()).all()
    return render_template('admin/students.html', students=students)


@app.route('/admin/students/<int:user_id>/toggle', methods=['POST'])
@admin_required
def admin_toggle_student(user_id):
    user = User.query.get_or_404(user_id)
    user.is_active = not user.is_active
    db.session.commit()
    flash(f'Compte de {user.full_name} {"activé" if user.is_active else "désactivé"}.', 'success')
    return redirect(url_for('admin_students'))


@app.route('/admin/courses')
@admin_required
def admin_courses():
    courses = Course.query.order_by(Course.created_at.desc()).all()
    categories = CourseCategory.query.order_by(CourseCategory.order).all()
    return render_template('admin/courses.html', courses=courses, categories=categories)


@app.route('/admin/courses/add', methods=['POST'])
@admin_required
def admin_add_course():
    title = request.form.get('title', '').strip()
    slug = request.form.get('slug', '').strip() or title.lower().replace(' ', '-').replace("'", '')
    category_id = request.form.get('category_id', type=int)
    description = request.form.get('description', '').strip()
    objectives = request.form.get('objectives', '').strip()
    program = request.form.get('program', '').strip()
    level_required = request.form.get('level_required', '').strip()
    duration = request.form.get('duration', '').strip()
    price = request.form.get('price', 0, type=float)

    if not all([title, category_id]):
        flash('Le titre et la catégorie sont obligatoires.', 'error')
        return redirect(url_for('admin_courses'))

    course = Course(title=title, slug=slug, category_id=category_id, description=description,
                    objectives=objectives, program=program, level_required=level_required,
                    duration=duration, price=price)
    db.session.add(course)
    db.session.commit()
    flash(f'Formation "{title}" ajoutée avec succès.', 'success')
    return redirect(url_for('admin_courses'))


@app.route('/admin/courses/<int:course_id>/toggle', methods=['POST'])
@admin_required
def admin_toggle_course(course_id):
    course = Course.query.get_or_404(course_id)
    course.is_active = not course.is_active
    db.session.commit()
    flash(f'Formation "{course.title}" {"activée" if course.is_active else "désactivée"}.', 'success')
    return redirect(url_for('admin_courses'))


@app.route('/admin/enrollments')
@admin_required
def admin_enrollments():
    enrollments = Enrollment.query.order_by(Enrollment.enrolled_at.desc()).all()
    return render_template('admin/enrollments.html', enrollments=enrollments)


@app.route('/admin/enrollments/<int:enrollment_id>/approve', methods=['POST'])
@admin_required
def admin_approve_enrollment(enrollment_id):
    enrollment = Enrollment.query.get_or_404(enrollment_id)
    enrollment.status = 'active'
    db.session.commit()
    flash('Inscription approuvée.', 'success')
    return redirect(url_for('admin_enrollments'))


@app.route('/admin/enrollments/<int:enrollment_id>/reject', methods=['POST'])
@admin_required
def admin_reject_enrollment(enrollment_id):
    enrollment = Enrollment.query.get_or_404(enrollment_id)
    enrollment.status = 'cancelled'
    db.session.commit()
    flash('Inscription refusée.', 'info')
    return redirect(url_for('admin_enrollments'))


@app.route('/admin/groups')
@admin_required
def admin_groups():
    groups = Group.query.order_by(Group.created_at.desc()).all()
    courses = Course.query.filter_by(is_active=True).all()
    students = User.query.filter_by(role='student', is_active=True).all()
    return render_template('admin/groups.html', groups=groups, courses=courses, students=students)


@app.route('/admin/groups/add', methods=['POST'])
@admin_required
def admin_add_group():
    name = request.form.get('name', '').strip()
    course_id = request.form.get('course_id', type=int)
    teacher_name = request.form.get('teacher_name', '').strip()
    schedule = request.form.get('schedule', '').strip()
    max_students = request.form.get('max_students', 15, type=int)

    if not all([name, course_id]):
        flash('Le nom et la formation sont obligatoires.', 'error')
        return redirect(url_for('admin_groups'))

    group = Group(name=name, course_id=course_id, teacher_name=teacher_name, schedule=schedule, max_students=max_students)
    db.session.add(group)
    db.session.commit()
    flash(f'Groupe "{name}" créé.', 'success')
    return redirect(url_for('admin_groups'))


@app.route('/admin/groups/<int:group_id>/add-member', methods=['POST'])
@admin_required
def admin_add_group_member(group_id):
    group = Group.query.get_or_404(group_id)
    user_id = request.form.get('user_id', type=int)
    if user_id:
        existing = GroupMember.query.filter_by(group_id=group_id, user_id=user_id).first()
        if not existing:
            db.session.add(GroupMember(group_id=group_id, user_id=user_id))
            db.session.commit()
            flash('Élève ajouté au groupe.', 'success')
        else:
            flash('Cet élève est déjà dans le groupe.', 'info')
    return redirect(url_for('admin_groups'))


@app.route('/admin/payments')
@admin_required
def admin_payments():
    payments = Payment.query.order_by(Payment.created_at.desc()).all()
    students = User.query.filter_by(role='student').all()
    return render_template('admin/payments.html', payments=payments, students=students)


@app.route('/admin/payments/add', methods=['POST'])
@admin_required
def admin_add_payment():
    user_id = request.form.get('user_id', type=int)
    amount = request.form.get('amount', 0, type=float)
    method = request.form.get('method', '').strip()
    description = request.form.get('description', '').strip()
    status = request.form.get('status', 'completed')

    if not all([user_id, amount]):
        flash('L\'élève et le montant sont obligatoires.', 'error')
        return redirect(url_for('admin_payments'))

    payment = Payment(user_id=user_id, amount=amount, method=method, description=description,
                      status=status, paid_at=datetime.utcnow() if status == 'completed' else None,
                      reference=f'PAY-{uuid.uuid4().hex[:8].upper()}')
    db.session.add(payment)
    db.session.commit()
    flash('Paiement enregistré.', 'success')
    return redirect(url_for('admin_payments'))


@app.route('/admin/files')
@admin_required
def admin_files():
    files = CourseFile.query.order_by(CourseFile.created_at.desc()).all()
    courses = Course.query.filter_by(is_active=True).all()
    return render_template('admin/files.html', files=files, courses=courses)


@app.route('/admin/files/upload', methods=['POST'])
@admin_required
def admin_upload_file():
    course_id = request.form.get('course_id', type=int)
    title = request.form.get('title', '').strip()
    file_type = request.form.get('file_type', 'pdf')
    file = request.files.get('file')

    if not all([course_id, title, file]):
        flash('Tous les champs sont obligatoires.', 'error')
        return redirect(url_for('admin_files'))

    if file and allowed_file(file.filename):
        original_name = secure_filename(file.filename)
        ext = original_name.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        cf = CourseFile(course_id=course_id, title=title, file_type=file_type,
                        filename=filename, original_name=original_name,
                        file_size=os.path.getsize(os.path.join(app.config['UPLOAD_FOLDER'], filename)),
                        uploaded_by=current_user.id)
        db.session.add(cf)
        db.session.commit()
        flash('Fichier uploadé avec succès.', 'success')
    else:
        flash('Type de fichier non autorisé.', 'error')
    return redirect(url_for('admin_files'))


@app.route('/admin/files/<int:file_id>/delete', methods=['POST'])
@admin_required
def admin_delete_file(file_id):
    f = CourseFile.query.get_or_404(file_id)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], f.filename)
    if os.path.exists(filepath):
        os.remove(filepath)
    db.session.delete(f)
    db.session.commit()
    flash('Fichier supprimé.', 'success')
    return redirect(url_for('admin_files'))


@app.route('/admin/blog')
@admin_required
def admin_blog():
    posts = BlogPost.query.order_by(BlogPost.created_at.desc()).all()
    categories = BlogCategory.query.all()
    return render_template('admin/blog.html', posts=posts, categories=categories)


@app.route('/admin/blog/add', methods=['POST'])
@admin_required
def admin_add_post():
    title = request.form.get('title', '').strip()
    slug = request.form.get('slug', '').strip() or title.lower().replace(' ', '-').replace("'", '')
    content = request.form.get('content', '').strip()
    excerpt = request.form.get('excerpt', '').strip()
    category_id = request.form.get('category_id', type=int)
    is_published = request.form.get('is_published') == 'on'

    if not all([title, content]):
        flash('Le titre et le contenu sont obligatoires.', 'error')
        return redirect(url_for('admin_blog'))

    post = BlogPost(title=title, slug=slug, content=content, excerpt=excerpt,
                    category_id=category_id, author_id=current_user.id,
                    is_published=is_published, published_at=datetime.utcnow() if is_published else None)
    db.session.add(post)
    db.session.commit()
    flash('Article publié.', 'success')
    return redirect(url_for('admin_blog'))


@app.route('/admin/blog/<int:post_id>/toggle', methods=['POST'])
@admin_required
def admin_toggle_post(post_id):
    post = BlogPost.query.get_or_404(post_id)
    post.is_published = not post.is_published
    if post.is_published and not post.published_at:
        post.published_at = datetime.utcnow()
    db.session.commit()
    flash(f'Article {"publié" if post.is_published else "dépublié"}.', 'success')
    return redirect(url_for('admin_blog'))


@app.route('/admin/stats')
@admin_required
def admin_stats():
    from sqlalchemy import func, extract

    monthly_enrollments = db.session.query(
        extract('month', Enrollment.enrolled_at).label('month'),
        func.count(Enrollment.id).label('count')
    ).group_by('month').all()

    monthly_payments = db.session.query(
        extract('month', Payment.created_at).label('month'),
        func.coalesce(func.sum(Payment.amount), 0).label('total')
    ).filter_by(status='completed').group_by('month').all()

    category_stats = db.session.query(
        CourseCategory.name,
        func.count(Enrollment.id).label('count')
    ).join(Course, Course.category_id == CourseCategory.id).join(
        Enrollment, Enrollment.course_id == Course.id
    ).group_by(CourseCategory.name).all()

    return render_template('admin/stats.html',
                           monthly_enrollments=monthly_enrollments,
                           monthly_payments=monthly_payments,
                           category_stats=category_stats)


@app.route('/admin/messages')
@admin_required
def admin_contact_messages():
    messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).all()
    return render_template('admin/messages.html', messages=messages)


@app.route('/admin/messages/<int:msg_id>/read', methods=['POST'])
@admin_required
def admin_mark_message_read(msg_id):
    msg = ContactMessage.query.get_or_404(msg_id)
    msg.is_read = True
    db.session.commit()
    return jsonify({'status': 'ok'})


# ─── INSCRIPTION FROM FORMATION PAGE ─────────────────────────────────────────

@app.route('/inscription/<slug>', methods=['POST'])
def inscription(slug):
    course = Course.query.filter_by(slug=slug).first_or_404()
    if not current_user.is_authenticated:
        flash('Veuillez vous connecter ou créer un compte pour vous inscrire.', 'info')
        return redirect(url_for('login', next=url_for('formation_detail', slug=slug)))

    existing = Enrollment.query.filter_by(user_id=current_user.id, course_id=course.id).first()
    if existing:
        flash('Vous êtes déjà inscrit à cette formation.', 'info')
    else:
        enrollment = Enrollment(user_id=current_user.id, course_id=course.id, status='pending')
        db.session.add(enrollment)
        db.session.commit()
        flash(f'Votre demande d\'inscription à "{course.title}" a été envoyée !', 'success')
    return redirect(url_for('formation_detail', slug=slug))


# ─── ERROR HANDLERS ───────────────────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return render_template('errors/404.html'), 404


@app.errorhandler(403)
def forbidden(e):
    return render_template('errors/403.html'), 403


@app.errorhandler(500)
def server_error(e):
    return render_template('errors/500.html'), 500
