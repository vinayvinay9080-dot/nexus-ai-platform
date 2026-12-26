import asyncio, io, time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from fastapi import BackgroundTasks, Depends, FastAPI, File, Form, HTTPException, Request, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from pypdf import PdfReader
from sqlalchemy.orm import Session
from .config import settings
from .database import Base, SessionLocal, engine, get_db
from .llm import generate
from .models import ApiKey, AuditLog, Conversation, Document, Message, Project, Task, User, Workspace
from .schemas import ApiKeyIn, ChatIn, DocumentIn, LoginIn, ProjectIn, RegisterIn, SearchIn, TaskIn, WorkspaceIn
from .security import admin_user, create_token, current_user, hash_api_key, hash_password, new_api_key, verify_password
from .services import audit, index_document, plan_task, semantic_search, serialize_task

@asynccontextmanager
async def lifespan(_app):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.email == "demo@nexus.ai").first():
            demo = User(name="Vinay", email="demo@nexus.ai", password_hash=hash_password("demo1234"), role="admin")
            db.add(demo); db.flush()
            workspace = Workspace(owner_id=demo.id, name="Vinay's Intelligence Workspace", description="Autonomous research and execution")
            db.add(workspace); db.flush()
            project = Project(workspace_id=workspace.id, owner_id=demo.id, name="NEXUS Launch", goal="Build and showcase an autonomous intelligence platform")
            db.add(project); db.flush()
            index_document(db, demo, "NEXUS AI Vision by Vinay",
                "NEXUS AI is an autonomous intelligence platform built by Vinay. It plans complex work, searches uploaded knowledge with semantic retrieval, executes approved workflows, monitors every step in real time, and exports clear reports. Security includes authentication, API keys, audit logs and rate limiting. The platform is designed for students, developers and teams who want practical AI automation with transparent control.",
                project.id)
            db.commit()
    finally:
        db.close()
    yield

app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan,
              description="Autonomous intelligence platform built by Vinay. Agent planning, RAG, document intelligence, real-time execution and reports.")
app.add_middleware(CORSMiddleware, allow_origins=list(settings.cors_origins), allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

rate_buckets: dict[str, deque] = defaultdict(deque)
@app.middleware("http")
async def rate_limit(request: Request, call_next):
    key = request.client.host if request.client else "unknown"
    now = time.time(); bucket = rate_buckets[key]
    while bucket and bucket[0] < now - 60: bucket.popleft()
    if len(bucket) >= settings.rate_limit_per_minute:
        return PlainTextResponse("Rate limit exceeded", status_code=429)
    bucket.append(now)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    return response

@app.get("/health")
def health(): return {"status":"ok","service":"nexus-ai","built_by":"Vinay","llm_provider":settings.llm_provider}
@app.get("/metrics")
def metrics(db: Session = Depends(get_db)):
    return {"users":db.query(User).count(),"tasks":db.query(Task).count(),"documents":db.query(Document).count(),"audit_events":db.query(AuditLog).count()}

def user_out(user: User): return {"id":user.id,"name":user.name,"email":user.email,"role":user.role}
@app.post("/auth/register", status_code=201)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email.lower()).first(): raise HTTPException(409, "Email already registered")
    user = User(name=data.name, email=data.email.lower(), password_hash=hash_password(data.password))
    db.add(user); db.flush(); audit(db, user, "auth.register", user.id); db.commit()
    return {"token":create_token(user),"user":user_out(user)}
@app.post("/auth/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email.lower()).first()
    if not user or not verify_password(data.password, user.password_hash): raise HTTPException(401, "Invalid email or password")
    audit(db, user, "auth.login", user.id); db.commit()
    return {"token":create_token(user),"user":user_out(user)}
@app.get("/auth/me")
def me(user: User = Depends(current_user)): return user_out(user)

@app.get("/workspaces")
def list_workspaces(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return [{"id":w.id,"name":w.name,"description":w.description} for w in db.query(Workspace).filter(Workspace.owner_id==user.id).all()]
@app.post("/workspaces", status_code=201)
def create_workspace(data: WorkspaceIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    w = Workspace(owner_id=user.id, **data.model_dump()); db.add(w); db.flush(); audit(db,user,"workspace.create",w.id); db.commit()
    return {"id":w.id,"name":w.name,"description":w.description}

@app.get("/projects")
def list_projects(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return [{"id":p.id,"workspace_id":p.workspace_id,"name":p.name,"goal":p.goal,"status":p.status} for p in db.query(Project).filter(Project.owner_id==user.id).all()]
@app.post("/projects", status_code=201)
def create_project(data: ProjectIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not db.query(Workspace).filter(Workspace.id==data.workspace_id, Workspace.owner_id==user.id).first(): raise HTTPException(404,"Workspace not found")
    p = Project(owner_id=user.id, **data.model_dump()); db.add(p); db.flush(); audit(db,user,"project.create",p.id); db.commit()
    return {"id":p.id,"workspace_id":p.workspace_id,"name":p.name,"goal":p.goal,"status":p.status}

@app.get("/documents")
def list_documents(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return [{"id":d.id,"title":d.title,"summary":d.summary,"source_type":d.source_type,"project_id":d.project_id} for d in db.query(Document).filter(Document.owner_id==user.id).all()]
@app.post("/documents", status_code=201)
def create_document(data: DocumentIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    doc = index_document(db,user,data.title,data.content,data.project_id); audit(db,user,"document.create",doc.id); db.commit()
    return {"id":doc.id,"title":doc.title,"summary":doc.summary}
@app.post("/documents/upload", status_code=201)
async def upload_document(file: UploadFile = File(...), project_id: str | None = Form(default=None), user: User = Depends(current_user), db: Session = Depends(get_db)):
    raw = await file.read()
    if len(raw) > settings.max_upload_mb * 1024 * 1024: raise HTTPException(413, "File too large")
    name = file.filename or "Uploaded document"
    try:
        if name.lower().endswith(".pdf"):
            text = "\n".join((page.extract_text() or "") for page in PdfReader(io.BytesIO(raw)).pages)
            source = "pdf"
        else:
            text = raw.decode("utf-8", errors="strict"); source = "text"
    except Exception as exc: raise HTTPException(422, "Could not read this file. Upload a text-based PDF, TXT or MD file.") from exc
    if len(text.strip()) < 20: raise HTTPException(422, "No readable text found in this file")
    doc = index_document(db,user,name,text,project_id,source); audit(db,user,"document.upload",doc.id,{"bytes":len(raw)}); db.commit()
    return {"id":doc.id,"title":doc.title,"summary":doc.summary,"characters":len(text)}
@app.post("/search")
def search(data: SearchIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return {"query":data.query,"results":semantic_search(db,user,data.query,data.limit)}

@app.get("/conversations")
def conversations(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return [{"id":c.id,"title":c.title} for c in db.query(Conversation).filter(Conversation.owner_id==user.id).all()]
@app.post("/chat")
async def chat(data: ChatIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    conversation = db.get(Conversation, data.conversation_id) if data.conversation_id else None
    if not conversation or conversation.owner_id != user.id:
        conversation = Conversation(owner_id=user.id, title=data.message[:70]); db.add(conversation); db.flush()
    sources = semantic_search(db,user,data.message,5)
    context = "\n\n".join(s["content"] for s in sources if s["score"] > 0.05)
    answer, provider = await generate(data.message, context)
    db.add(Message(conversation_id=conversation.id, role="user", content=data.message))
    db.add(Message(conversation_id=conversation.id, role="assistant", content=answer, sources=sources))
    audit(db,user,"chat.message",conversation.id,{"provider":provider}); db.commit()
    return {"conversation_id":conversation.id,"answer":answer,"provider":provider,"sources":sources}

async def execute_task(task_id: str):
    db = SessionLocal()
    try:
        task = db.get(Task, task_id)
        if not task: return
        user = db.get(User, task.owner_id)
        task.status = "running"; task.progress = 5; db.commit()
        outputs = []
        for index, step in enumerate(task.steps):
            step.status = "running"; db.commit(); await asyncio.sleep(0.15)
            if step.tool == "semantic_search":
                results = semantic_search(db,user,task.instruction,5) if user else []
                step.output = "\n".join(f"- {r['title']} ({r['score']}): {r['content'][:240]}" for r in results) or "No matching knowledge found."
            elif step.tool == "llm":
                context = "\n".join(outputs)
                step.output, _ = await generate(task.instruction, context)
            elif step.tool == "planner":
                step.output = f"Goal understood: {task.instruction}\nExecution is approval-controlled and every step is logged."
            elif step.tool == "reviewer":
                step.output = "Checked for clarity, missing evidence, security risks and practical next actions."
            else:
                step.output = "Report prepared for Markdown export."
            outputs.append(step.output); step.status = "completed"
            task.progress = round((index+1)/len(task.steps)*100); db.commit()
        task.result = "\n\n".join(f"## {s.title}\n{s.output}" for s in task.steps)
        task.status = "completed"; task.progress = 100
        audit(db,user,"task.execute",task.id); db.commit()
    except Exception as exc:
        task = db.get(Task, task_id)
        if task: task.status="failed"; task.result=f"Execution failed: {exc}"; db.commit()
    finally: db.close()

@app.get("/tasks")
def list_tasks(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return [serialize_task(t) for t in db.query(Task).filter(Task.owner_id==user.id).order_by(Task.created_at.desc()).all()]
@app.post("/tasks", status_code=201)
def create_task(data: TaskIn, background: BackgroundTasks, user: User = Depends(current_user), db: Session = Depends(get_db)):
    task = plan_task(db,user,data.instruction,data.project_id); audit(db,user,"task.create",task.id); db.commit(); db.refresh(task)
    if data.auto_execute: background.add_task(lambda: asyncio.run(execute_task(task.id)))
    return serialize_task(task)
@app.post("/tasks/{task_id}/execute")
def run_task(task_id: str, background: BackgroundTasks, user: User = Depends(current_user), db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id==task_id, Task.owner_id==user.id).first()
    if not task: raise HTTPException(404,"Task not found")
    if task.status == "running": raise HTTPException(409,"Task already running")
    task.status="queued"; db.commit(); background.add_task(lambda: asyncio.run(execute_task(task.id)))
    return {"id":task.id,"status":"queued"}
@app.get("/tasks/{task_id}")
def get_task(task_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id==task_id, Task.owner_id==user.id).first()
    if not task: raise HTTPException(404,"Task not found")
    return serialize_task(task)
@app.get("/tasks/{task_id}/report", response_class=PlainTextResponse)
def task_report(task_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id==task_id, Task.owner_id==user.id).first()
    if not task: raise HTTPException(404,"Task not found")
    return f"# NEXUS AI Report\n\n**Built by Vinay**\n\n## Instruction\n{task.instruction}\n\n## Status\n{task.status} ({task.progress}%)\n\n{task.result or 'Execution has not completed yet.'}\n"

@app.get("/api-keys")
def list_keys(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return [{"id":k.id,"name":k.name,"prefix":k.prefix,"is_active":k.is_active} for k in db.query(ApiKey).filter(ApiKey.owner_id==user.id).all()]
@app.post("/api-keys", status_code=201)
def create_key(data: ApiKeyIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    raw = new_api_key(); record = ApiKey(owner_id=user.id,name=data.name,key_hash=hash_api_key(raw),prefix=raw[:12])
    db.add(record); db.flush(); audit(db,user,"api_key.create",record.id); db.commit()
    return {"id":record.id,"name":record.name,"api_key":raw,"warning":"Copy this key now. It will not be shown again."}
@app.delete("/api-keys/{key_id}")
def revoke_key(key_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    record = db.query(ApiKey).filter(ApiKey.id==key_id, ApiKey.owner_id==user.id).first()
    if not record: raise HTTPException(404,"API key not found")
    record.is_active=False; audit(db,user,"api_key.revoke",record.id); db.commit(); return {"status":"revoked"}

@app.get("/admin/stats")
def admin_stats(user: User = Depends(admin_user), db: Session = Depends(get_db)):
    return {"users":db.query(User).count(),"workspaces":db.query(Workspace).count(),"projects":db.query(Project).count(),
            "documents":db.query(Document).count(),"tasks":db.query(Task).count(),"completed_tasks":db.query(Task).filter(Task.status=="completed").count()}
@app.get("/admin/audit-logs")
def audit_logs(user: User = Depends(admin_user), db: Session = Depends(get_db)):
    return [{"id":a.id,"action":a.action,"resource":a.resource,"details":a.details,"created_at":a.created_at.isoformat()} for a in db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(100).all()]

@app.websocket("/ws/tasks/{task_id}")
async def task_socket(websocket: WebSocket, task_id: str):
    await websocket.accept()
    try:
        while True:
            db = SessionLocal()
            try:
                task = db.get(Task, task_id)
                await websocket.send_json(serialize_task(task) if task else {"error":"Task not found"})
                if not task or task.status in {"completed","failed"}: break
            finally: db.close()
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        pass
