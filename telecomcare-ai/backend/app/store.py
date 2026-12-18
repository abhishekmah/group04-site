import json
from pathlib import Path
from .config import settings
db = {"customers": {}, "tickets": [], "chats": []}
fs = None

def init_store():
    global fs
    try:
        import firebase_admin
        from firebase_admin import credentials, firestore
        if firebase_admin._apps:
            fs = firestore.client()
        elif settings.firebase_service_account_json or settings.firebase_service_account_path:
            cred = (credentials.Certificate(json.loads(settings.firebase_service_account_json))
                    if settings.firebase_service_account_json else credentials.Certificate(settings.firebase_service_account_path))
            firebase_admin.initialize_app(cred, {"projectId": settings.firebase_project_id} if settings.firebase_project_id else None)
            fs = firestore.client()
    except Exception as e:
        print("Firebase unavailable; using demo memory store:", e)

def customer(cid):
    if fs:
        doc = fs.collection("customers").document(cid).get()
        if doc.exists: return doc.to_dict() | {"customer_id": cid}
    if cid not in db["customers"]:
        db["customers"][cid] = {"customer_id":cid,"name":"Demo Customer","mobile_masked":"******1001",
        "service_type":"Postpaid + Fiber","plan":"Unlimited Plus","monthly_rent":799,
        "data_used_gb":128,"data_limit_gb":200,"bill_amount":943.82,"bill_due_date":"2026-12-28","account_status":"Active"}
    return db["customers"][cid]

def add_ticket(ticket):
    if fs: fs.collection("tickets").document(ticket["ticket_id"]).set(ticket)
    else: db["tickets"].insert(0,ticket)
    return ticket

def tickets(cid):
    if fs:
        return [d.to_dict() for d in fs.collection("tickets").where("customer_id","==",cid).stream()]
    return [t for t in db["tickets"] if t["customer_id"]==cid]

def save_chat(chat):
    if fs: fs.collection("chat_sessions").add(chat)
    else: db["chats"].append(chat)
