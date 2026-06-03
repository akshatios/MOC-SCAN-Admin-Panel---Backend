import jwt
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from bson import ObjectId
from core.config import jwt_settings

def _to_str_id(obj_id) -> str:
    if isinstance(obj_id, ObjectId):
        return str(obj_id)
    return str(obj_id)

def create_token(
    user_doc: Dict[str, Any],
    expires_minutes: Optional[int] = None
) -> str:
    if not user_doc or "_id" not in user_doc:
        raise ValueError("user_doc must include _id")

    secret = jwt_settings.SUGAR_VALUE
    expire_minutes = (
        expires_minutes
        if expires_minutes is not None
        else getattr(jwt_settings, "TOKEN_EXPIRE_MINUTES", 60 * 24 * 1)
    )

    now = datetime.now()
    exp = now + timedelta(minutes=expire_minutes)

    # Ensure permissions is a list copied from DB (avoid mutating original)
    permissions = user_doc.get("permissions")
    if permissions is None:
        permissions = []
    else:
        # force to list (in case it's a tuple or something else)
        permissions = list(permissions)

    claims = {
        "_id": _to_str_id(user_doc["_id"]),
        "email": user_doc.get("email"),
        "role": user_doc.get("role"),
        "permissions": permissions,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp())
    }

    token = jwt.encode(claims, secret, algorithm="HS256")
    return token
