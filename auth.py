import uuid 
from datetime import datetime, timezone
from itsdangerous import TimestampSigner, SignatureExpired, BadSignature

SECRET_KEY = "very_secret_key_for_signing_tokens"

signer = TimestampSigner(SECRET_KEY)

def generate_user_id() -> str:
    return str(uuid.uuid4())
def create_session_token(user_id: str) -> str:
    return signer.sign(user_id).decode('utf-8')
def verify_session_token(token: str) -> tuple [str | None, bool]:
    try:
        usingned_date, token_timestamp = signer.unsign(token, max_age=300, return_timestamp=True)
        user_id = usingned_date.decode('utf-8')
        token_timestamp = token_timestamp.replace(tzinfo=timezone.utc)
        now = datetime.now(timezone.utc)
        age_seconds = (now - token_timestamp).total_seconds()
        should_update = age_seconds >= 180
        return user_id, should_update
    except (SignatureExpired, BadSignature):
        return None, False
