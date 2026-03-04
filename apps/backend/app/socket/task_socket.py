import socketio
from app.utils.security import decode_token
from app.config import settings

sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins=settings.allowed_origins,
    logger=False,
    engineio_logger=False,
)


@sio.event
async def connect(sid: str, environ: dict, auth: dict | None) -> None:
    token = (auth or {}).get("token")
    if not token:
        raise socketio.exceptions.ConnectionRefusedError("Authentication required")
    try:
        user_id = decode_token(token, settings.jwt_secret)
        await sio.save_session(sid, {"user_id": user_id})
    except Exception:
        raise socketio.exceptions.ConnectionRefusedError("Invalid token")


@sio.event
async def disconnect(sid: str) -> None:
    session = await sio.get_session(sid)
    user_id = session.get("user_id")
    print(f"User {user_id} disconnected")


@sio.event
async def join_project(sid: str, data: dict) -> None:
    project_id = data.get("project_id")
    if project_id:
        await sio.enter_room(sid, f"project:{project_id}")


@sio.event
async def leave_project(sid: str, data: dict) -> None:
    project_id = data.get("project_id")
    if project_id:
        await sio.leave_room(sid, f"project:{project_id}")


async def emit_task_event(event: str, project_id: str, data: dict) -> None:
    await sio.emit(event, data, room=f"project:{project_id}")
