from typing import Annotated

import httpx
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from shared.config import AUTH_SESSION_URL, DEMO_MODE


_bearer = HTTPBearer(auto_error=False)
_DEMO_SESSIONS = {"demo-sam": "SAM", "demo-alex": "ALEX"}


def _invalid_session() -> HTTPException:
    return HTTPException(
        status_code=401,
        detail="A valid student session is required.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def _session_unavailable() -> HTTPException:
    return HTTPException(status_code=503, detail="The Auth Service is unavailable.")


def require_student(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> str:
    if credentials is None:
        raise _invalid_session()

    if DEMO_MODE:
        student_id = _DEMO_SESSIONS.get(credentials.credentials)
        if student_id is None:
            raise _invalid_session()
        return student_id

    try:
        response = httpx.get(
            AUTH_SESSION_URL,
            headers={"Authorization": f"Bearer {credentials.credentials}"},
            timeout=3.0,
            follow_redirects=False,
        )
    except httpx.RequestError as exc:
        raise _session_unavailable() from exc

    if response.status_code in (401, 403):
        raise _invalid_session()
    if not response.is_success:
        raise _session_unavailable()

    try:
        session = response.json()
    except ValueError as exc:
        raise _session_unavailable() from exc

    student_id = session.get("student_id") if isinstance(session, dict) else None
    if not isinstance(student_id, str) or not student_id.strip():
        raise _session_unavailable()
    return student_id
