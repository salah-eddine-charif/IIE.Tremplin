from flask import render_template, request, flash, redirect, url_for
from app import app, db
from models import ContactMessage
import logging

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/services')
def services():
    return render_template('services.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        try:
            # Get form data
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            phone = request.form.get('phone', '').strip()
            subject = request.form.get('subject', '').strip()
            message = request.form.get('message', '').strip()
            
            # Basic validation
            if not all([name, email, subject, message]):
                flash('Tous les champs obligatoires doivent être remplis.', 'error')
                return render_template('contact.html')
            
            # Create new contact message
            contact_msg = ContactMessage(
                name=name,
                email=email,
                phone=phone if phone else None,
                subject=subject,
                message=message
            )
            
            db.session.add(contact_msg)
            db.session.commit()
            
            flash('Votre message a été envoyé avec succès! Nous vous répondrons dans les plus brefs délais.', 'success')
            logging.info(f'New contact message from {name} ({email})')
            
            return redirect(url_for('contact'))
            
        except Exception as e:
            logging.error(f'Error saving contact message: {e}')
            flash('Une erreur est survenue lors de l\'envoi de votre message. Veuillez réessayer.', 'error')
            return render_template('contact.html')
    
    return render_template('contact.html')
