# CARESPEAK — Understand Care. In Your Language.

**A voice-first, multilingual hospital discharge companion.**

CARESPEAK helps patients and caregivers understand clinician-approved hospital discharge instructions in English, Tamil, and Hindi. It supports voice and text questions, simple explanations, understanding checks, and escalation of questions that cannot be safely answered.

## Problem

Patients and caregivers may struggle to understand discharge instructions after leaving the hospital, especially when instructions are complex or not available in their preferred language. Misunderstanding instructions can affect recovery and follow-up care.

## Solution

CARESPEAK provides a simple multilingual interface to help users understand their discharge instructions and identify questions that need attention from their care team.

## Key features

- English, Tamil, and Hindi language options
- Voice input where browser support is available
- Text-based questions and spoken responses
- Explanations based on approved discharge information
- Safe fallback for unsupported questions
- Care-team escalation workflow
- Sample patient data for demonstration

## Technology

- Frontend: HTML, CSS, JavaScript
- Voice: Browser Web Speech API and speech synthesis
- Containerization: Docker and Docker Compose
- Backend: FastAPI and Python (backend integration is under development)
- Database: SQLite (backend component)
- AI: Gemini API (backend component)

## Run the frontend locally

1. Clone or download this repository.
2. Open `index.html` in Google Chrome or Microsoft Edge.
3. Choose English, Tamil, or Hindi.
4. Try the sample questions.

Microphone support depends on browser permissions and compatibility.

## Run using Docker

Install Docker Desktop, open a terminal in the repository folder, and run:

```bash
docker compose up -d
```

Open:

http://localhost:3000

To stop:

```bash
docker compose down
```

The current Docker Compose setup serves the frontend. It does not yet start the FastAPI backend.

## Backend

The planned backend uses FastAPI, SQLite, and Gemini. Backend API integration with the frontend is still in progress.

Copy `.env.example` to `.env` when configuring the backend and add your own API key locally. Never commit real API keys or secrets.

## Safety and limitations

- All sample patient information is fictional.
- This is a hackathon prototype, not a clinical product.
- It does not diagnose conditions, prescribe medicines, or change treatment instructions.
- Unsupported or unverified questions should be escalated rather than answered with guesses.
- The local prototype escalation queue is not a live hospital notification system.
- Clinical, security, privacy, and language validation are required before real-world use.

## Future development

- Reliable PDF and scanned-document extraction
- Source-grounded answers with references to discharge instructions
- Clinician-reviewed multilingual content
- Secure patient and care-team authentication
- Hospital dashboard and escalation notifications
- Improved teach-back and recovery progress tracking

## Demo flow

1. Select a language.
2. Ask a sample discharge-related question.
3. Hear or read the explanation.
4. Ask an unsupported question.
5. Demonstrate safe escalation.
6. Explain the prototype's limitations and future plans.

**CARESPEAK — Understand Care. In Your Language.**
