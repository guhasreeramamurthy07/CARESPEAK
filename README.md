# CARESPEAK — Understand Care. In Your Language.

A browser-based hackathon prototype for voice-first, multilingual explanations of hospital discharge instructions.

## Run locally
1. Unzip the project.
2. Open `index.html` in Google Chrome or Microsoft Edge.
3. Allow microphone permission when prompted.
4. Choose English, Tamil, or Hindi.
5. Try the sample questions shown in the app.

No installation, API key, database, or server is required for this demo.

## Demo questions
- “When should I take my medicine?”
- “When is my follow-up?”
- “What should I do if I have a fever?”
- “Can I drive tomorrow?” (should be escalated because the sample plan does not cover it)

## Features
- Language selection (English, Tamil, Hindi)
- Voice input using browser Web Speech API where supported
- Text-based questions
- Simple, pre-reviewed sample explanations
- Spoken answers using browser speech synthesis
- Basic understanding workflow can be demonstrated verbally; a structured quiz can be added next
- Safe fallback for unsupported questions
- Local care-team escalation queue and CSV export
- Upload a plain-text (`.txt`) discharge plan for the prototype evidence display

## Important prototype limitations
- The sample patient and instructions are fictional.
- Answers are a small curated demo set, not a production-grade medical AI.
- Uploading a new `.txt` file updates the displayed plan; the prototype's answer matcher is intentionally conservative and does not automatically generate new answers from uploaded content.
- Speech recognition quality and available voices depend on the browser, operating system, and network.
- The escalation queue is local to the browser and is not sent to a real hospital.
- This is not for diagnosis, treatment decisions, prescriptions, or emergencies.

## Suggested next development steps
1. Add document parsing and retrieval (PDF/DOCX) with citations to exact instruction passages.
2. Add a clinician-reviewed content workflow and authenticated hospital dashboard.
3. Add patient comprehension checks with teach-back questions derived from approved instructions.
4. Add secure backend, encryption, audit logs, consent, retention controls, and role-based access.
5. Conduct clinical, language, accessibility, and security validation before any real patient use.

## Suggested demo script
1. Select Tamil.
2. Ask the medicine question by voice.
3. Tap “Repeat answer” to hear the Tamil response.
4. Ask an unsupported question.
5. Show the care-team follow-up queue and export its CSV.
6. Explain that the demo uses fictional patient data and that real deployment requires hospital integration and clinical governance.
