from sqlalchemy.orm import Session
from .models import AuditLog, Document, DocumentChunk, Task, TaskStep, User
from .rag import chunk_text, cosine, embed, summarize

def audit(db: Session, user: User | None, action: str, resource: str = "", details: dict | None = None):
    db.add(AuditLog(user_id=user.id if user else None, action=action, resource=resource, details=details or {}))

def index_document(db: Session, user: User, title: str, content: str, project_id: str | None = None, source_type: str = "text") -> Document:
    doc = Document(owner_id=user.id, project_id=project_id, title=title, content=content, summary=summarize(content), source_type=source_type)
    db.add(doc); db.flush()
    for i, chunk in enumerate(chunk_text(content)):
        db.add(DocumentChunk(document_id=doc.id, owner_id=user.id, position=i, content=chunk, embedding=embed(chunk)))
    return doc

def semantic_search(db: Session, user: User, query: str, limit: int = 5) -> list[dict]:
    q = embed(query)
    rows = db.query(DocumentChunk, Document).join(Document, Document.id == DocumentChunk.document_id).filter(DocumentChunk.owner_id == user.id).all()
    scored = []
    for chunk, doc in rows:
        score = cosine(q, chunk.embedding or [])
        scored.append({"document_id":doc.id,"title":doc.title,"chunk_id":chunk.id,"score":round(float(score),4),"content":chunk.content})
    return sorted(scored, key=lambda x: x["score"], reverse=True)[:limit]

def plan_task(db: Session, user: User, instruction: str, project_id: str | None = None) -> Task:
    lower = instruction.lower()
    steps = [("Understand the goal and constraints", "planner")]
    if any(word in lower for word in ["document", "pdf", "file", "research", "search", "knowledge", "analyze", "analyse"]):
        steps.append(("Search the knowledge base for relevant evidence", "semantic_search"))
    steps += [
        ("Break the work into an executable action plan", "planner"),
        ("Generate the main output", "llm"),
        ("Review quality, risks and next actions", "reviewer"),
        ("Prepare an exportable report", "report"),
    ]
    task = Task(owner_id=user.id, project_id=project_id, instruction=instruction, status="planned")
    db.add(task); db.flush()
    for i, (title, tool) in enumerate(steps):
        db.add(TaskStep(task_id=task.id, position=i, title=title, tool=tool))
    return task

def serialize_task(task: Task) -> dict:
    return {"id":task.id,"instruction":task.instruction,"status":task.status,"progress":task.progress,"result":task.result,
            "project_id":task.project_id,"created_at":task.created_at.isoformat() if task.created_at else None,
            "steps":[{"id":s.id,"position":s.position,"title":s.title,"tool":s.tool,"status":s.status,"output":s.output} for s in task.steps]}
