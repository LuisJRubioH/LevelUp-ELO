"""Spec 004 delivery LC (FR-100): the notification socket reads what the client sends.

The browser answers each {"type": "ping"} with {"type": "pong"}. A server that never reads its
socket also stops reading the protocol's pong frames, and uvicorn's keepalive
(--ws-ping-interval 10 --ws-ping-timeout 10) then closes it with 1011 about 50 s after it opens —
found in the 40-student load rehearsal of 2026-12-24. Reading the socket also notices at once a
client that left, instead of at the next ping 30 s later.
"""

import time


def _room(api_client, headers):
    user_id = api_client.get("/api/auth/me", headers=headers).json()["user_id"]
    return f"student_{user_id}"


def test_spec004_lc_the_socket_keeps_delivering_after_the_client_answers(
    api_client, student_token, student_headers
):
    """FR-100: the client's answers are read and dropped; events still arrive."""
    import threading

    from api.websocket.notifications import notify_sync

    room = _room(api_client, student_headers)
    with api_client.websocket_connect(f"/api/ws/notifications/{room}") as socket:
        socket.send_json({"token": student_token})
        assert socket.receive_json()["type"] == "connected"
        for _ in range(40):  # more than uvicorn's default queue of 32 unread messages
            socket.send_json({"type": "pong"})
        sender = threading.Thread(
            target=notify_sync, args=(room, "procedure_graded", {"submission_id": 9})
        )
        sender.start()
        sender.join(timeout=10)
        assert socket.receive_json() == {"type": "procedure_graded", "submission_id": 9}


class _FakeSocket:
    """Just enough of a WebSocket to drive the handler: what the client sends, in order."""

    def __init__(self, incoming):
        self.incoming = list(incoming)
        self.sent = []
        self.headers = {}

    async def accept(self):
        pass

    async def receive_text(self):
        return self.incoming.pop(0)["text"]

    async def receive(self):
        return self.incoming.pop(0)

    async def send_json(self, data):
        self.sent.append(data)

    async def close(self, code=1000, reason=None):
        self.sent.append({"closed": code})


def test_spec004_lc_the_server_reads_the_answers_and_sees_the_client_leave(monkeypatch):
    """FR-100: every message the client sends after signing in is read, and the client's close
    ends the handler at once — not at the next ping, 30 s later — leaving its room."""
    import asyncio
    import json

    from api.websocket import connections, notifications

    monkeypatch.setattr(notifications, "_authorise_room", lambda token, room: (4242, True))
    monkeypatch.setattr(connections, "origin_allowed", lambda websocket: True)
    room = "student_4242"
    socket = _FakeSocket(
        [{"type": "websocket.receive", "text": json.dumps({"token": "t"})}]
        + [{"type": "websocket.receive", "text": '{"type": "pong"}'}] * 40
        + [{"type": "websocket.disconnect", "code": 1001}]
    )

    async def run():
        started = time.monotonic()
        await asyncio.wait_for(notifications.websocket_notifications(socket, room), timeout=5)
        return time.monotonic() - started

    elapsed = asyncio.run(run())
    assert elapsed < 5
    assert socket.incoming == []  # every answer read
    assert socket.sent[0] == {"type": "connected", "room": room}
    assert room not in notifications._rooms
    assert 4242 not in connections._by_user or not connections._by_user[4242]
