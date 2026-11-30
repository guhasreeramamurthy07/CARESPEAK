import os
import tempfile
from pydantic import BaseModel
from services.escalation_service import (
    create_escalation,
    get_escalation_analytics,
    get_all_escalations,
    update_escalation_status
)
from services.safety_service import check_safety_alert
from services.progress_service import (
    initialize_progress_table,
    add_recovery_task,
    get_recovery_tasks,
    update_recovery_task,
    get_progress_summary
)
from services.ai_service import (
    ask_gemini,
    evaluate_teach_back,
    generate_recovery_timeline
)
class ChatRequest(BaseModel):
    question: str
    discharge_text: str
    language: str = "English"

from fastapi import UploadFile, File, HTTPException
from services.document_service import extract_text_from_pdf
from fastapi import FastAPI

app = FastAPI(
    title="CARESPEAK API",
    description="Understand Care. In Your Language.",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to CARESPEAK!",
        "status": "Backend is running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "project": "CARESPEAK"
    }


@app.post("/upload-discharge")
async def upload_discharge(file: UploadFile = File(...)):

    # Validate file type
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    # Read uploaded file
    contents = await file.read()

    # Limit upload size to 10 MB
    if len(contents) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="File size must be less than 10 MB."
        )

    if not contents.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    temp_path = None

    try:
        # Save temporarily with a safe generated filename
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        ) as temp_file:
            temp_file.write(contents)
            temp_path = temp_file.name

        # Extract PDF text
        extracted_text = extract_text_from_pdf(temp_path)

        if not extracted_text:
            raise HTTPException(
                status_code=422,
                detail="No selectable text found. This PDF may need OCR."
            )

        return {
            "message": "Discharge document uploaded successfully!",
            "filename": file.filename,
            "extracted_text": extracted_text
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
        await file.close()


@app.post("/chat")
async def chat_with_patient(request: ChatRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    if not request.discharge_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Discharge instructions are required."
        )

    if len(request.discharge_text) > 20000:
        raise HTTPException(
            status_code=413,
            detail="Discharge text is too long for this prototype."
        )

    allowed_languages = ["English", "Tamil", "Hindi"]

    if request.language not in allowed_languages:
        raise HTTPException(
            status_code=400,
            detail="Supported languages: English, Tamil and Hindi."
        )

    try:
        answer = ask_gemini(
            question=request.question,
            discharge_text=request.discharge_text,
            language=request.language
        )

        return {
            "project": "CARESPEAK",
            "question": request.question,
            "language": request.language,
            "answer": answer
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail="AI assistant is temporarily unavailable. Please try again."
        )



class TeachBackRequest(BaseModel):
    instruction: str
    patient_response: str
    discharge_text: str
    language: str = "English"


@app.post("/teach-back")
def teach_back(request: TeachBackRequest):

    if not request.instruction.strip():
        raise HTTPException(
            status_code=400,
            detail="Please provide an instruction."
        )

    if not request.patient_response.strip():
        raise HTTPException(
            status_code=400,
            detail="Please provide your explanation."
        )

    if len(request.discharge_text) > 20000:
        raise HTTPException(
            status_code=400,
            detail="Discharge text is too long."
        )

    if request.language not in ["English", "Tamil", "Hindi"]:
        raise HTTPException(
            status_code=400,
            detail="Unsupported language."
        )

    try:
        feedback = evaluate_teach_back(
            instruction=request.instruction,
            patient_response=request.patient_response,
            discharge_text=request.discharge_text,
            language=request.language
        )

        return {
            "project": "CARESPEAK",
            "feature": "Teach-Back",
            "feedback": feedback
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error))


class TimelineRequest(BaseModel):
    discharge_text: str
    language: str = "English"


@app.post("/recovery-timeline")
def recovery_timeline(request: TimelineRequest):

    if not request.discharge_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Please provide discharge instructions."
        )

    if len(request.discharge_text) > 20000:
        raise HTTPException(
            status_code=400,
            detail="Discharge text is too long."
        )

    if request.language not in ["English", "Tamil", "Hindi"]:
        raise HTTPException(
            status_code=400,
            detail="Unsupported language."
        )

    try:
        timeline = generate_recovery_timeline(
            discharge_text=request.discharge_text,
            language=request.language
        )

        return {
            "project": "CARESPEAK",
            "feature": "Recovery Timeline",
            "timeline": timeline
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error))


class SafetyRequest(BaseModel):
    message: str


@app.post("/safety-alert")
def safety_alert(request: SafetyRequest):

    try:
        result = check_safety_alert(request.message)

        return {
            "project": "CARESPEAK",
            "feature": "Safety Alert",
            **result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


class EscalationRequest(BaseModel):
    question: str
    language: str = "English"


@app.post("/escalate")
def escalate_question(request: EscalationRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Please enter your question."
        )

    if len(request.question) > 2000:
        raise HTTPException(
            status_code=400,
            detail="Question is too long."
        )

    if request.language not in ["English", "Tamil", "Hindi"]:
        raise HTTPException(
            status_code=400,
            detail="Unsupported language."
        )

    try:
        result = create_escalation(
            question=request.question,
            language=request.language
        )

        return {
            "project": "CARESPEAK",
            "feature": "Human Escalation",
            **result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

@app.get("/analytics/summary")
def analytics_summary():

    try:
        analytics = get_escalation_analytics()

        return {
            "project": "CARESPEAK",
            "feature": "Hospital Analytics",
            "analytics": analytics
        }

    except Exception as error:
        print(f"Analytics error: {error}")
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve analytics."
        )


class RecoveryTaskRequest(BaseModel):
    task_name: str
    description: str = ""


class UpdateTaskRequest(BaseModel):
    status: str


@app.post("/progress/tasks")
def create_progress_task(request: RecoveryTaskRequest):

    if len(request.task_name) > 200:
        raise HTTPException(
            status_code=400,
            detail="Task name is too long."
        )

    if len(request.description) > 1000:
        raise HTTPException(
            status_code=400,
            detail="Description is too long."
        )

    try:
        task = add_recovery_task(
            request.task_name,
            request.description
        )
        return {"task": task}

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.get("/progress/tasks")
def list_progress_tasks():
    return {"tasks": get_recovery_tasks()}


@app.patch("/progress/tasks/{task_id}")
def complete_progress_task(
    task_id: str,
    request: UpdateTaskRequest
):

    try:
        result = update_recovery_task(
            task_id,
            request.status
        )

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Recovery task not found."
            )

        return result

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.get("/progress/summary")
def progress_summary():
    return {
        "progress": get_progress_summary()
    }


class EscalationStatusRequest(BaseModel):
    status: str


@app.get("/care-team/escalations")
def view_escalations():
    tickets = get_all_escalations()

    return {
        "total_tickets": len(tickets),
        "tickets": tickets
    }


@app.patch("/care-team/escalations/{ticket_id}")
def update_ticket_status(
    ticket_id: str,
    request: EscalationStatusRequest
):
    try:
        result = update_escalation_status(
            ticket_id,
            request.status
        )

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Escalation ticket not found."
            )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
