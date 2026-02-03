# CareerPath Mastery: AI-Powered Career Guidance System

CareerPath Mastery is a production-ready web application designed to help students discover their ideal career paths using traditional Machine Learning. Built with **Django REST Framework** and **MongoDB**, it features a sleek **Glassmorphic UI** and a robust prediction engine.

## 🚀 Key Features

- **ML Prediction Engine**: Uses a Random Forest Classifier to predict career paths based on academic and behavioral data.
- **Sleek Frontend**: Built with Bootstrap 5, featuring dark mode, glassmorphism, and smooth animations.
- **Secure Authentication**: JWT-based auth with token rotation.
- **MongoDB Integration**: Flexible storage for complex career assessment history.
- **Admin Analytics**: Comprehensive dashboard for monitoring user growth and career trends.

## 🛠️ Tech Stack

- **Backend**: Django, Django REST Framework, Python 3.12
- **Database**: SQLite (Auth) & MongoDB (Data/ML)
- **Machine Learning**: Scikit-learn, Pandas, NumPy
- **Frontend**: HTML5, CSS3, Bootstrap 5, Chart.js
- **Security**: PyJWT, CORS Headers, Dotenv

## 📂 Project Structure

```text
career_guidance/
├── api/                  # Django App logic (Views, Serializers, ML Service)
├── career_guidance_backend/ # Project Configuration
├── ml_engine/            # ML Training scripts and serialized models (.pkl)
├── static/               # Global CSS/JS and assets
├── templates/            # HTML Templates (Base + Page specific)
├── manage.py             # Django entry point
└── .env                  # Environment variables
```

## ⚙️ Initial Setup

1. **Clone the project**
2. **Create Virtual Environment**:
   ```ps1
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
3. **Install Dependencies**:
   ```ps1
   pip install django djangorestframework pymongo django-cors-headers djangorestframework-simplejwt python-dotenv scikit-learn pandas joblib
   ```
4. **Environment Config**:
   Create a `.env` file based on the provided template.
5. **Database Migration**:
   ```ps1
   python manage.py migrate
   ```
6. **Train ML Model**:
   ```ps1
   python ml_engine/train_model.py
   ```
7. **Run Server**:
   ```ps1
   python manage.py runserver
   ```

## 🛡️ Security
The project implements:
- Password Hashing (PBKDF2)
- JWT Token Rotation (Blacklist enabled)
- CORS origin restrictions
- Clickjacking (X-Frame) protection

## 👨‍💻 Author
Developed for [College Name] Major Project.
