"""
TMPL-1 LINE Bot — Firestore User State Module
Extract and reuse per-user state across the LINE Bot template.
"""
import json
import logging
from typing import Any, Optional

logger = logging.getLogger(__name__)

HAS_FIREBASE = False
db = None


def init_firestore(cred_path: str) -> tuple:
    """
    Initialize Firebase Firestore.
    Returns (db_client, has_firestore).
    Call once at startup.
    """
    global db, HAS_FIREBASE

    try:
        import firebase_admin
        from firebase_admin import credentials, firestore
    except ImportError:
        logger.warning("firebase-admin not installed — Firestore disabled")
        return None, False

    if not cred_path:
        logger.warning("FIREBASE_CREDENTIALS_JSON not set — Firestore disabled")
        return None, False

    try:
        if not firebase_admin.get_app():
            cred = credentials.Certificate(json.loads(cred_path))
            firebase_admin.initialize_app(cred)
        db = firestore.client()
        HAS_FIREBASE = True
        logger.info("Firestore initialized")
        return db, True
    except Exception as e:
        logger.error(f"Firestore init failed: {e}")
        return None, False


def save_user_state(db, user_id: str, key: str, value: Any) -> bool:
    """
    Persist per-user state in Firestore.
    Callers should check db is not None before calling.
    """
    if not db:
        return False
    try:
        doc_ref = db.collection("users").document(user_id)
        doc_ref.set({key: value}, merge=True)
        return True
    except Exception as e:
        logger.error(f"save_user_state error: {e}")
        return False


def get_user_state(db, user_id: str, key: str, default: Any = None) -> Any:
    """
    Retrieve per-user state from Firestore.
    Returns default if key missing or db unavailable.
    """
    if not db:
        return default
    try:
        doc = db.collection("users").document(user_id).get()
        if doc.exists:
            return doc.to_dict().get(key, default)
        return default
    except Exception as e:
        logger.error(f"get_user_state error: {e}")
        return default


def set_user_context(db, user_id: str, context: dict) -> bool:
    """Set full context dict for a user (replaces all keys)."""
    if not db:
        return False
    try:
        db.collection("users").document(user_id).set(context, merge=False)
        return True
    except Exception as e:
        logger.error(f"set_user_context error: {e}")
        return False
