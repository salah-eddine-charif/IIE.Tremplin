# IIE Tremplin - Centre de Soutien Scolaire

## Overview

IIE Tremplin is a French educational support center website built with Flask. It's a multi-page web application that provides information about tutoring services and allows visitors to contact the center through a contact form. The application features a professional design with responsive layouts and French language content.

## System Architecture

### Backend Architecture
- **Framework**: Flask (Python web framework)
- **Database**: SQLAlchemy ORM with SQLite as default (configurable via DATABASE_URL environment variable)
- **Session Management**: Flask's built-in session handling with configurable secret key
- **Proxy Support**: Werkzeug ProxyFix middleware for deployment behind reverse proxies

### Frontend Architecture
- **Template Engine**: Jinja2 (Flask's default)
- **CSS Framework**: Bootstrap 5.3.0
- **Icons**: Font Awesome 6.4.0
- **Fonts**: Google Fonts (Inter family)
- **JavaScript**: Vanilla JavaScript for interactive features

### Database Schema
Simple contact message storage with the following model:
- **ContactMessage**: Stores visitor inquiries with fields for name, email, phone, subject, message, and timestamp

## Key Components

### Application Structure
- **app.py**: Main application factory with database configuration
- **main.py**: Application entry point
- **models.py**: Database models definition
- **routes.py**: URL routing and view functions
- **templates/**: HTML templates with base template inheritance
- **static/**: CSS and JavaScript assets

### Route Structure
- `/` - Homepage with hero section and service preview
- `/services` - Detailed services information
- `/about` - Company information and history
- `/contact` - Contact form and company contact details

### Key Features
- Responsive design with mobile-first approach
- Contact form with server-side validation
- Flash messaging system for user feedback
- Professional styling with custom orange/dark color scheme
- French language interface

## Data Flow

1. **User Navigation**: Users browse static pages (home, services, about)
2. **Contact Submission**: 
   - User fills contact form on `/contact` page
   - Form data validated on server-side
   - ContactMessage object created and saved to database
   - Success/error message flashed to user
   - User redirected back to contact page

3. **Template Rendering**: All pages extend base template for consistent navigation and styling

## External Dependencies

### Python Packages
- Flask: Web framework
- Flask-SQLAlchemy: Database ORM
- Werkzeug: WSGI utilities

### Frontend CDNs
- Bootstrap 5.3.0: UI framework
- Font Awesome 6.4.0: Icons
- Google Fonts: Typography (Inter font family)

### Environment Variables
- `SESSION_SECRET`: Flask session secret key
- `DATABASE_URL`: Database connection string (defaults to SQLite)

### Business Information
- **Location**: Lotis Hassna 2, Jabrane Khalil, Jabrane, El Jadida, Maroc
- **Phone**: 08.08.52.74.91
- **Email**: iie.tremplin@gmail.com
- **WhatsApp**: 06.02.73.98.32
- **Pricing**: Starting from 150 DH/hour for tutoring services

### Social Media Links
- **Facebook**: https://www.facebook.com/profile.php?id=100095525376003
- **Instagram**: https://www.instagram.com/iie.tremplin/
- **LinkedIn**: https://www.linkedin.com/company/42434845/
- **Google Business**: https://g.co/kgs/KiF7nGs
- **YouTube**: https://www.youtube.com/@iietremplin

## Deployment Strategy

### Development
- SQLite database for local development
- Debug mode enabled
- Application runs on host 0.0.0.0, port 5000

### Production Considerations
- Environment-based configuration for database and secrets
- ProxyFix middleware configured for reverse proxy deployment
- Database connection pooling configured
- Logging configured at DEBUG level

### Database Management
- Automatic table creation on application startup
- SQLAlchemy handles database migrations and schema management

## User Preferences

Preferred communication style: Simple, everyday language.

## Recent Changes

- **July 05, 2025**: Logo integration completed
  - Added official IIE Tremplin logo to navigation bar
  - Integrated logo in footer and homepage hero section  
  - Added Google Business Profile link (https://g.co/kgs/KiF7nGs)
  - Updated all social media sections with Google listing
  - Replaced placeholder images with real activity photos
  - Updated homepage and about page with professional training images

## Changelog

Changelog:
- July 05, 2025. Initial setup
- July 05, 2025. Logo and Google Business integration