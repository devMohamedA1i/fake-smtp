import asyncio
import json
import smtplib
import threading

from qa_fake_smtp import FakeSmtpServer
from qa_fake_smtp.cli import main


def _send_sync(port):
    smtp = smtplib.SMTP("127.0.0.1", port)
    try:
        smtp.sendmail(
            "alice@example.com",
            ["bob@example.com", "cy@example.com"],
            "Subject: Report\r\n\r\nBody text here.",
        )
    finally:
        smtp.quit()


def test_capture_message():
    async def scenario():
        server = FakeSmtpServer()
        await server.start()
        thread = threading.Thread(target=_send_sync, args=(server.port,))
        thread.start()
        while not server.messages:
            await asyncio.sleep(0.01)
        thread.join(timeout=5)
        messages = list(server.messages)
        await server.stop()
        return messages

    messages = asyncio.run(scenario())
    assert len(messages) == 1
    assert "alice@example.com" in messages[0]["mail_from"]
    assert len(messages[0]["rcpt_tos"]) == 2
    assert "Body text here." in messages[0]["data"]


def test_cli(capsys):
    assert main(["--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload and "bob@example.com" in payload[0]["rcpt_tos"][0]
