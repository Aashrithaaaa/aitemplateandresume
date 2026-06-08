# from fastapi import FastAPI, UploadFile, File, Body
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import JSONResponse, StreamingResponse
# from fastapi.staticfiles import StaticFiles
# from typing import List
# from io import BytesIO
# import os, re, textwrap
# from datetime import datetime

# # -------- AUTH + DB --------
# from auth.routes import router as auth_router
# from chat.routes import router as chat_router
# from db import chats_col, messages_col

# # -------- LOADERS --------
# from loaders.pdf_loader import extract_pdf_text
# from loaders.docx_loader import extract_docx_text
# from loaders.ppt_loader import extract_ppt_text
# from loaders.excel_loader import extract_excel_text
# from loaders.csv_loader import extract_csv_text
# from loaders.audio_loader import extract_audio_text

# # -------- RAG --------
# from chunker import chunk_pages
# from vector_store import clear_collection, store_chunks
# from gemini_chat import chat_with_rag

# # -------- RESUME --------
# from resume_chat import generate_resume
# from resume_parser import parse_resume
# from resume_pdf_template import build_resume_pdf

# app = FastAPI()

# # -------- ROUTERS --------
# app.include_router(auth_router)
# app.include_router(chat_router)

# # -------- CORS --------
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# UPLOAD_DIR = "uploads"
# os.makedirs(UPLOAD_DIR, exist_ok=True)

# # 🔥 SERVE IMAGES
# app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# # ================= FILE UPLOAD =================

# @app.post("/upload_files")
# async def upload_files(files: List[UploadFile] = File(...)):
#     all_chunks = []

#     try:
#         for f in files:
#             path = os.path.join(UPLOAD_DIR, f.filename)

#             with open(path, "wb") as out:
#                 out.write(await f.read())

#             ext = path.lower()

#             if ext.endswith(".pdf"):
#                 pages = extract_pdf_text(path)

#             elif ext.endswith(".docx"):
#                 pages = extract_docx_text(path)

#             elif ext.endswith((".ppt", ".pptx")):
#                 pages = extract_ppt_text(path)

#             elif ext.endswith((".xls", ".xlsx")):
#                 pages = extract_excel_text(path)

#             elif ext.endswith(".csv"):
#                 pages = extract_csv_text(path)

#             elif ext.endswith((".mp3", ".wav", ".m4a")):
#                 pages = extract_audio_text(path)

#             elif ext.endswith((".png", ".jpg", ".jpeg")):
#                 pages = [{
#                     "text": f"<img src='http://localhost:8000/uploads/{os.path.basename(path)}' />",
#                     "page": 1
#                 }]

#             else:
#                 raise ValueError("Unsupported file type")

#             all_chunks.extend(chunk_pages(pages))

#         clear_collection()
#         store_chunks(all_chunks)

#         return {"message": "Files uploaded", "chunks": len(all_chunks)}

#     except Exception as e:
#         return JSONResponse(status_code=500, content={"error": str(e)})


# # ================= 🔥 GET CHAT HISTORY =================

# @app.get("/chat/{session_id}")
# async def get_chat_history(session_id: str):
#     chat = chats_col.find_one({"session_id": session_id})
#     if not chat:
#         return []

#     messages = list(messages_col.find({"chat_id": chat["_id"]}))

#     return [
#         {
#             "role": m["role"],
#             "content": m["content"]
#         }
#         for m in messages
#     ]


# # ================= 🔥 SEND MESSAGE =================

# @app.post("/chat/send")
# async def send_message(payload: dict = Body(...)):
#     session_id = payload.get("chat_id")
#     prompt = payload.get("message")

#     if not prompt:
#         return JSONResponse(status_code=400, content={"error": "Empty message"})

#     chat = chats_col.find_one({"session_id": session_id})

#     if not chat:
#         chat = {
#             "session_id": session_id,
#             "title": prompt[:30],
#             "created_at": datetime.utcnow(),
#             "updated_at": datetime.utcnow()
#         }
#         chat_id = chats_col.insert_one(chat).inserted_id
#     else:
#         chat_id = chat["_id"]

#     # SAVE USER MESSAGE
#     messages_col.insert_one({
#         "chat_id": chat_id,
#         "role": "user",
#         "content": prompt,
#         "created_at": datetime.utcnow()
#     })

#     # AI RESPONSE
#     ai_response = chat_with_rag(str(chat_id), prompt)

#     # SAVE AI MESSAGE
#     messages_col.insert_one({
#         "chat_id": chat_id,
#         "role": "assistant",
#         "content": ai_response,
#         "created_at": datetime.utcnow()
#     })

#     return {"response": ai_response}


# # ================= EXISTING CHAT (KEEP) =================

# @app.post("/chat")
# async def chat_endpoint(payload: dict = Body(...)):
#     session_id = payload.get("session_id", str(datetime.utcnow().timestamp()))
#     prompt = payload.get("prompt", "").strip()

#     if not prompt:
#         return JSONResponse(status_code=400, content={"error": "Empty prompt"})

#     chat = chats_col.find_one({"session_id": session_id})
#     if not chat:
#         chat = {
#             "session_id": session_id,
#             "title": prompt[:30],
#             "created_at": datetime.utcnow(),
#             "updated_at": datetime.utcnow()
#         }
#         chat_id = chats_col.insert_one(chat).inserted_id
#     else:
#         chat_id = chat["_id"]

#     messages_col.insert_one({
#         "chat_id": chat_id,
#         "session_id": session_id,
#         "role": "user",
#         "content": prompt,
#         "created_at": datetime.utcnow()
#     })

#     ai_response = chat_with_rag(str(chat_id), prompt)

#     messages_col.insert_one({
#         "chat_id": chat_id,
#         "session_id": session_id,
#         "role": "assistant",
#         "content": ai_response,
#         "created_at": datetime.utcnow()
#     })

#     return {"response": ai_response}


# # ================= RESUME =================

# @app.post("/resume/chat")
# async def resume_chat(payload: dict = Body(...)):
#     prompt = payload.get("prompt")

#     if not prompt:
#         return JSONResponse(400, {"error": "prompt required"})

#     text = generate_resume(prompt)
#     return {"text": text}


# @app.post("/resume/pdf")
# async def resume_pdf(payload: dict = Body(...)):
#     text = payload.get("text")

#     if not text:
#         return JSONResponse(400, {"error": "text required"})

#     sections = parse_resume(text)

#     buffer = BytesIO()
#     build_resume_pdf(sections, buffer)

#     buffer.seek(0)

#     return StreamingResponse(
#         buffer,
#         media_type="application/pdf",
#         headers={"Content-Disposition": "attachment; filename=resume.pdf"},
#     )


# # ================= DOCUMENT PDF =================
# @app.post("/export_pdf_template")
# async def export_pdf_template(payload: dict = Body(...)):
#     import re
#     import requests
#     import os
#     from io import BytesIO
#     from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
#     from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
#     from reportlab.lib.pagesizes import A4
#     from reportlab.lib.units import inch
#     from reportlab.lib import colors

#     # Handle BOTH formats
#     sections = payload.get("sections", [])
#     html = payload.get("html", "")
#     tpl = payload.get("template", {})

#     # If template is a string, parse it
#     if isinstance(tpl, str):
#         try:
#             import json
#             tpl = json.loads(tpl)
#         except:
#             tpl = {}

#     # Convert sections to HTML if needed
#     if sections and not html:
#         html_parts = []
#         for sec in sections:
#             html_parts.append(f"<h2>{sec.get('section', '')}</h2>")
#             if sec.get('content'):
#                 html_parts.append(f"<p>{sec.get('content', '')}</p>")
#             if sec.get('images'):
#                 for img in sec.get('images', []):
#                     img_url = img if isinstance(img, str) else img.get('url', '')
#                     if img_url:
#                         html_parts.append(f'<img src="{img_url}" />')
#         html = "".join(html_parts)

#     if not html:
#         return JSONResponse(400, {"error": "No content provided"})

#     buffer = BytesIO()

#     # Apply template settings
#     margin = tpl.get("margin", 50)
#     font_name = tpl.get("font", "Helvetica")
#     body_size = tpl.get("bodySize", 12)
#     line_height = tpl.get("lineHeight", 1.4)
#     show_border = tpl.get("border", False)

#     doc = SimpleDocTemplate(
#         buffer,
#         pagesize=A4,
#         leftMargin=margin,
#         rightMargin=margin,
#         topMargin=margin,
#         bottomMargin=margin,
#     )

#     styles = getSampleStyleSheet()
    
#     heading_style = ParagraphStyle(
#         'CustomHeading',
#         parent=styles['Heading2'],
#         fontName='Helvetica-Bold',
#         fontSize=16,
#         spaceAfter=12,
#     )
    
#     body_style = ParagraphStyle(
#         'CustomBody',
#         parent=styles['Normal'],
#         fontName=font_name,
#         fontSize=body_size,
#         leading=body_size * line_height,
#         spaceAfter=10,
#     )

#     story = []

#     # 🔥 IMPROVED: Extract images with better pattern matching
#     img_tags = re.findall(r'src=["\']([^"\']+)["\']', html)
#     print(f"🔥 Found images: {img_tags}")  # Debug: Check terminal

#     # Process text blocks
#     blocks = re.split(r'(<h2>.*?</h2>)', html)

#     for block in blocks:
#         block = block.strip()
#         if not block:
#             continue

#         if block.startswith("<h2>") and block.endswith("</h2>"):
#             text = re.sub("<[^>]+>", "", block)
#             story.append(Paragraph(text, heading_style))
#             story.append(Spacer(1, 8))
#         else:
#             # Remove image tags from text (so they don't appear as text)
#             clean = re.sub(r'<img[^>]+>', '', block)
#             clean = re.sub("<[^>]+>", "", clean)
#             clean = clean.replace('\n', ' ').strip()
#             if clean:
#                 story.append(Paragraph(clean, body_style))
#                 story.append(Spacer(1, 12))

#     # 🔥 IMPROVED: Add images with better path handling
#     for img_src in img_tags:
#         try:
#             print(f"🔥 Processing image: {img_src}")  # Debug
            
#             # Case 1: Local file path (/uploads/... or http://localhost:8000/uploads/...)
#             if 'uploads/' in img_src or 'localhost:8000/uploads' in img_src:
#                 # Extract filename
#                 filename = os.path.basename(img_src)
#                 local_path = os.path.join('uploads', filename)
#                 print(f"🔥 Looking for file at: {local_path}")  # Debug
                
#                 if os.path.exists(local_path):
#                     img = Image(local_path, width=5*inch, height=3*inch)
#                     story.append(img)
#                     story.append(Spacer(1, 12))
#                     print(f"✅ Image added from local: {local_path}")
#                 else:
#                     print(f"❌ File not found: {local_path}")
#                 continue
            
#             # Case 2: HTTP URL
#             if img_src.startswith('http'):
#                 print(f"🔥 Downloading from URL: {img_src}")
#                 response = requests.get(img_src, timeout=5)
#                 if response.status_code == 200:
#                     img_data = BytesIO(response.content)
#                     img = Image(img_data, width=5*inch, height=3*inch)
#                     story.append(img)
#                     story.append(Spacer(1, 12))
#                     print(f"✅ Image added from URL")
#                 else:
#                     print(f"❌ HTTP error: {response.status_code}")
                    
#         except Exception as e:
#             print(f"❌ Image error for {img_src}: {e}")
#             continue

#     def draw_border(canvas, doc):
#         if show_border:
#             width, height = A4
#             canvas.setStrokeColor(colors.black)
#             canvas.setLineWidth(1)
#             canvas.rect(20, 20, width - 40, height - 40)

#     doc.build(story, onFirstPage=draw_border, onLaterPages=draw_border)
#     buffer.seek(0)

#     return StreamingResponse(
#         buffer,
#         media_type="application/pdf",
#         headers={"Content-Disposition": "attachment; filename=document.pdf"},
#     )


# @app.post("/save_document")
# async def save_document(payload: dict = Body(...)):
#     session_id = payload.get("session_id")
#     sections = payload.get("sections")

#     if not session_id or sections is None:
#         return {"error": "Missing data"}

#     # 🔥 FIND CHAT FIRST
#     chat = chats_col.find_one({"session_id": str(session_id)})

#     if not chat:
#         return {"error": "Chat not found"}

#     # 🔥 UPDATE USING _id (GUARANTEED MATCH)
#     chats_col.update_one(
#         {"_id": chat["_id"]},
#         {"$set": {"document": sections}}
#     )

#     return {"message": "Saved"}
# @app.get("/get_document/{session_id}")
# async def get_document(session_id: str):
#     print(f"🔍 Looking for document with session_id: {session_id}")
    
#     chat = chats_col.find_one({"session_id": session_id})

#     if not chat:
#         print(f"❌ No chat found for session_id: {session_id}")
#         return []
    
#     if "document" not in chat:
#         print(f"⚠️ Chat found but no 'document' field")
#         return []
    
#     print(f"✅ Found document with {len(chat['document'])} sections")
#     for i, sec in enumerate(chat['document']):
#         print(f"   Section {i}: {sec.get('section')} - Images: {len(sec.get('images', []))}")
    
#     return chat["document"]
from fastapi import FastAPI, UploadFile, File, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from typing import List
from io import BytesIO
import os, re, textwrap
from datetime import datetime

# -------- AUTH + DB --------
from auth.routes import router as auth_router
from chat.routes import router as chat_router
from db import chats_col, messages_col

# -------- LOADERS --------
from loaders.pdf_loader import extract_pdf_text
from loaders.docx_loader import extract_docx_text
from loaders.ppt_loader import extract_ppt_text
from loaders.excel_loader import extract_excel_text
from loaders.csv_loader import extract_csv_text
from loaders.audio_loader import extract_audio_text

# -------- RAG --------
from chunker import chunk_pages
from vector_store import clear_collection, store_chunks
from gemini_chat import chat_with_rag

# -------- RESUME --------
from resume_chat import generate_resume
from resume_parser import parse_resume
from resume_pdf_template import build_resume_pdf

app = FastAPI()

# -------- ROUTERS --------
app.include_router(auth_router)
app.include_router(chat_router)

# -------- CORS --------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# 🔥 SERVE IMAGES
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# ================= FILE UPLOAD =================

@app.post("/upload_files")
async def upload_files(files: List[UploadFile] = File(...)):
    all_chunks = []

    try:
        for f in files:
            path = os.path.join(UPLOAD_DIR, f.filename)

            with open(path, "wb") as out:
                out.write(await f.read())

            ext = path.lower()

            if ext.endswith(".pdf"):
                pages = extract_pdf_text(path)

            elif ext.endswith(".docx"):
                pages = extract_docx_text(path)

            elif ext.endswith((".ppt", ".pptx")):
                pages = extract_ppt_text(path)

            elif ext.endswith((".xls", ".xlsx")):
                pages = extract_excel_text(path)

            elif ext.endswith(".csv"):
                pages = extract_csv_text(path)

            elif ext.endswith((".mp3", ".wav", ".m4a")):
                pages = extract_audio_text(path)

            elif ext.endswith((".png", ".jpg", ".jpeg")):
                pages = [{
                    "text": f"<img src='http://localhost:8000/uploads/{os.path.basename(path)}' />",
                    "page": 1
                }]

            else:
                raise ValueError("Unsupported file type")

            all_chunks.extend(chunk_pages(pages))

        clear_collection()
        store_chunks(all_chunks)

        return {"message": "Files uploaded", "chunks": len(all_chunks)}

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})


# ================= 🔥 GET CHAT HISTORY =================

@app.get("/chat/{session_id}")
async def get_chat_history(session_id: str):
    print(f"🔍 Getting chat history for session: {session_id}")
    chat = chats_col.find_one({"session_id": session_id})
    if not chat:
        print(f"❌ No chat found")
        return []

    messages = list(messages_col.find({"chat_id": chat["_id"]}))
    print(f"✅ Found {len(messages)} messages")

    return [
        {
            "role": m["role"],
            "content": m["content"]
        }
        for m in messages
    ]


# ================= 🔥 SEND MESSAGE =================

@app.post("/chat/send")
async def send_message(payload: dict = Body(...)):
    session_id = payload.get("chat_id")
    prompt = payload.get("message")
    images = payload.get("images", [])

    if not prompt:
        return JSONResponse(status_code=400, content={"error": "Empty message"})

    print(f"📨 Sending message for session: {session_id}")
    print(f"   Prompt: {prompt[:50]}...")
    print(f"   Images: {len(images)}")

    chat = chats_col.find_one({"session_id": session_id})

    if not chat:
        chat = {
            "session_id": session_id,
            "title": prompt[:30],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        chat_id = chats_col.insert_one(chat).inserted_id
        print(f"✅ Created new chat with ID: {chat_id}")
    else:
        chat_id = chat["_id"]
        print(f"✅ Using existing chat with ID: {chat_id}")

    # SAVE USER MESSAGE
    messages_col.insert_one({
        "chat_id": chat_id,
        "role": "user",
        "content": prompt,
        "created_at": datetime.utcnow()
    })

    # AI RESPONSE
    ai_response = chat_with_rag(str(chat_id), prompt)

    # SAVE AI MESSAGE
    messages_col.insert_one({
        "chat_id": chat_id,
        "role": "assistant",
        "content": ai_response,
        "created_at": datetime.utcnow()
    })

    # Parse sections from AI response and save with images
    sections = []
    regex = r'\*\*(.*?)\*\*\n([\s\S]*?)(?=\n\*\*|$)'
    matches = re.findall(regex, ai_response)
    for match in matches:
        sections.append({
            "section": match[0].strip(),
            "content": match[1].strip(),
            "images": []
        })

# ✅ MOVE THIS OUTSIDE LOOP
    if sections:
        existing_chat = chats_col.find_one({"_id": chat_id})
        existing_doc = existing_chat.get("document", []) if existing_chat else []

        updated_doc = existing_doc + sections

        chats_col.update_one(
            {"_id": chat_id},
            {"$set": {"document": updated_doc}}
        )

        print(f"✅ Saved {len(sections)} sections with {len(images)} images")

    return {"response": ai_response}


# ================= EXISTING CHAT (KEEP) =================

@app.post("/chat")
async def chat_endpoint(payload: dict = Body(...)):
    session_id = payload.get("session_id", str(datetime.utcnow().timestamp()))
    prompt = payload.get("prompt", "").strip()

    if not prompt:
        return JSONResponse(status_code=400, content={"error": "Empty prompt"})

    chat = chats_col.find_one({"session_id": session_id})
    if not chat:
        chat = {
            "session_id": session_id,
            "title": prompt[:30],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        chat_id = chats_col.insert_one(chat).inserted_id
    else:
        chat_id = chat["_id"]

    messages_col.insert_one({
        "chat_id": chat_id,
        "session_id": session_id,
        "role": "user",
        "content": prompt,
        "created_at": datetime.utcnow()
    })

    ai_response = chat_with_rag(str(chat_id), prompt)

    messages_col.insert_one({
        "chat_id": chat_id,
        "session_id": session_id,
        "role": "assistant",
        "content": ai_response,
        "created_at": datetime.utcnow()
    })

    return {"response": ai_response}


# ================= RESUME =================

@app.post("/resume/chat")
async def resume_chat(payload: dict = Body(...)):
    prompt = payload.get("prompt")

    if not prompt:
        return JSONResponse(400, {"error": "prompt required"})

    text = generate_resume(prompt)
    return {"text": text}


@app.post("/resume/pdf")
async def resume_pdf(payload: dict = Body(...)):
    text = payload.get("text")

    if not text:
        return JSONResponse(400, {"error": "text required"})

    sections = parse_resume(text)

    buffer = BytesIO()
    build_resume_pdf(sections, buffer)

    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=resume.pdf"},
    )


# ================= DOCUMENT PDF =================

@app.post("/export_pdf_template")
async def export_pdf_template(payload: dict = Body(...)):
    import re
    import requests
    import os
    from io import BytesIO
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import inch
    from reportlab.lib import colors

    sections = payload.get("sections", [])
    html = payload.get("html", "")
    tpl = payload.get("template", {})

    if isinstance(tpl, str):
        try:
            import json
            tpl = json.loads(tpl)
        except:
            tpl = {}

    if sections and not html:
        html_parts = []
        for sec in sections:
            html_parts.append(f"<h2>{sec.get('section', '')}</h2>")
            if sec.get('content'):
                html_parts.append(f"<p>{sec.get('content', '')}</p>")
            if sec.get('images'):
                for img in sec.get('images', []):
                    img_url = img if isinstance(img, str) else img.get('url', '')
                    if img_url:
                        html_parts.append(f'<img src="{img_url}" />')
        html = "".join(html_parts)

    if not html:
        return JSONResponse(400, {"error": "No content provided"})

    buffer = BytesIO()

    margin = tpl.get("margin", 50)
    font_name = tpl.get("font", "Helvetica")
    body_size = tpl.get("bodySize", 12)
    line_height = tpl.get("lineHeight", 1.4)
    show_border = tpl.get("border", False)

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=margin,
        bottomMargin=margin,
    )

    styles = getSampleStyleSheet()
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=16,
        spaceAfter=12,
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontName=font_name,
        fontSize=body_size,
        leading=body_size * line_height,
        spaceAfter=10,
    )
    story = []

    parts = re.split(r'(<h2>.*?</h2>|<img[^>]+>)', html)

    for part in parts:
        part = part.strip()
        if not part:
            continue

        # ✅ HEADING
        if part.startswith("<h2>"):
            text = re.sub("<[^>]+>", "", part)
            story.append(Paragraph(text, heading_style))
            story.append(Spacer(1, 8))

        # ✅ IMAGE (FIXED POSITION)
        elif part.startswith("<img"):
            img_src_match = re.search(r'src=["\']([^"\']+)["\']', part)
            if img_src_match:
                img_src = img_src_match.group(1)

                try:
                    if 'uploads/' in img_src:
                        filename = os.path.basename(img_src)
                        local_path = os.path.join('uploads', filename)

                        if os.path.exists(local_path):
                            img = Image(local_path, width=5*inch, height=3*inch)
                            story.append(img)
                            story.append(Spacer(1, 12))

                    elif img_src.startswith('http'):
                        response = requests.get(img_src, timeout=5)
                        if response.status_code == 200:
                            img_data = BytesIO(response.content)
                            img = Image(img_data, width=5*inch, height=3*inch)
                            story.append(img)
                            story.append(Spacer(1, 12))

                except Exception as e:
                    print(f"Image error: {e}")

        # ✅ TEXT
        else:
            clean = re.sub("<[^>]+>", "", part)
            clean = clean.replace('\n', ' ').strip()

            if clean:
                story.append(Paragraph(clean, body_style))
                story.append(Spacer(1, 12))
    # story = []


    # img_tags = re.findall(r'src=["\']([^"\']+)["\']', html)
    # blocks = re.split(r'(<h2>.*?</h2>)', html)

    # for block in blocks:
    #     block = block.strip()
    #     if not block:
    #         continue

    #     if block.startswith("<h2>") and block.endswith("</h2>"):
    #         text = re.sub("<[^>]+>", "", block)
    #         story.append(Paragraph(text, heading_style))
    #         story.append(Spacer(1, 8))
    #     else:
    #         clean = re.sub(r'<img[^>]+>', '', block)
    #         clean = re.sub("<[^>]+>", "", clean)
    #         clean = clean.replace('\n', ' ').strip()
    #         if clean:
    #             story.append(Paragraph(clean, body_style))
    #             story.append(Spacer(1, 12))

    # for img_src in img_tags:
    #     try:
    #         if 'uploads/' in img_src or 'localhost:8000/uploads' in img_src:
    #             filename = os.path.basename(img_src)
    #             local_path = os.path.join('uploads', filename)
                
    #             if os.path.exists(local_path):
    #                 img = Image(local_path, width=5*inch, height=3*inch)
    #                 story.append(img)
    #                 story.append(Spacer(1, 12))
    #             continue
            
    #         if img_src.startswith('http'):
    #             response = requests.get(img_src, timeout=5)
    #             if response.status_code == 200:
    #                 img_data = BytesIO(response.content)
    #                 img = Image(img_data, width=5*inch, height=3*inch)
    #                 story.append(img)
    #                 story.append(Spacer(1, 12))
    #     except Exception as e:
    #         print(f"Image error: {e}")
    #         continue

    def draw_border(canvas, doc):
        if show_border:
            width, height = A4
            canvas.setStrokeColor(colors.black)
            canvas.setLineWidth(1)
            canvas.rect(20, 20, width - 40, height - 40)

    doc.build(story, onFirstPage=draw_border, onLaterPages=draw_border)
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=document.pdf"},
    )


@app.post("/save_document")
async def save_document(payload: dict = Body(...)):
    session_id = payload.get("session_id")
    sections = payload.get("sections")

    if not session_id or sections is None:
        return {"error": "Missing data"}

    print(f"💾 Saving document for session: {session_id}")
    print(f"   Sections: {len(sections)}")

    chat = chats_col.find_one({"session_id": str(session_id)})

    if not chat:
        print(f"❌ Chat not found")
        return {"error": "Chat not found"}

    chats_col.update_one(
        {"_id": chat["_id"]},
        {"$set": {"document": sections}}
    )
    
    print(f"✅ Document saved successfully")
    return {"message": "Saved"}


@app.get("/get_document/{session_id}")
async def get_document(session_id: str):
    print(f"🔍 Getting document for session: {session_id}")
    
    chat = chats_col.find_one({"session_id": session_id})

    if not chat:
        print(f"❌ No chat found")
        return []
    
    if "document" not in chat:
        print(f"⚠️ No document field")
        return []
    
    print(f"✅ Returning {len(chat['document'])} sections")
    return chat["document"]