# Project Report Structure: Career Guidance System

## 1. Introduction
- Background and Motivation
- Problem Statement
- Objectives

## 2. Requirement Analysis
- Functional Requirements (Auth, Assessment, Predictions)
- Non-Functional Requirements (Security, Scalability, Responsiveness)
- Tech Stack Rationale (Why Django? Why MongoDB? Why Random Forest?)

## 3. System Design
- **Architecture**: Clean Architecture with Service Layer.
- **Database Schema**: Relational for Auth, Document-based for Career Data.
- **ML Flow**: Frontend Input -> API Sanitization -> ML Service -> Confidence Score -> MongoDB Persistence.

## 4. Implementation Details
- Frontend: Bootstrap 5 + Glassmorphism.
- Backend: RESTful APIs with DRF.
- ML: Scikit-learn Random Forest implementation details.

## 5. Result and Analysis
- Model Accuracy Results.
- Sample API Responses.
- Visual Charts from Dashboard.

## 6. Conclusion and Future Scope
- Integration of live job market APIs.
- Deep learning for expanded behavioral analysis.

---

# PPT Outline (Slide by Slide)

1. **Title Slide**: Project Name, Your Name, Supervisor Name.
2. **Abstract**: 30-second summary.
3. **Problem Statement**: Why is career guidance difficult for students?
4. **Proposed Solution**: AI-Powered Guidance System.
5. **Tech Stack**: Backend, Frontend, ML tools.
6. **Architecture Diagram**: How data flows from UI to ML.
7. **Database Highlights**: MongoDB for flexibility + SQLite for Auth.
8. **ML Model**: Random Forest logic and accuracy results.
9. **DEMO Screenshots**: Landing page, Assessment, Dashboard.
10. **Security**: JWT tokens, .env usage.
11. **Conclusion**: Impact of the project.

---

# Potential Viva Questions & Answers

**Q1: Why did you choose Random Forest over simple Logistic Regression?**
*A: Random Forest is an ensemble method that handles non-linear relationships and multi-class classification better than Logistic Regression. It also provides feature importance, helping us see which skills weigh more.*

**Q2: Why use MongoDB specifically for career data?**
*A: Career assessments are semi-structured. A document-based store like MongoDB allows us to store varying interests, goal descriptions, and arrays of scores without rigid schema changes.*

**Q3: How do you secure user data during transmission?**
*A: We use JWT (JSON Web Tokens) for authentication. Every request includes a Bearer token. We also implemented CORS protection to ensure only our frontend can talk to our API.*

**Q4: What is the significance of the "Confidence Score" in your output?**
*A: The ML model outputs probabilities for each class. The Confidence Score is the highest probability among them. It tells the student how certain the AI is about that specific career match.*

---

# Resume Bullet Points

- Designed and implemented an AI-powered Career Guidance System using **Django REST Framework** and **MongoDB**.
- Developed a high-performance **Random Forest Classifier** achieving ~99% accuracy in predicting career paths based on academic and behavioral features.
- Engineered a **Glassmorphic UI** using **Bootstrap 5** and **Chart.js** for interactive data visualization and user assessments.
- Implemented secure **JWT authentication** with token rotation and production-grade security headers.
- Built a custom **Admin Analytics Dashboard** to monitor real-time career trends and manage multi-source datasets.
