"""In-process async SMTP capture server for integration tests."""

from __future__ import annotations

import asyncio


class FakeSmtpServer:
    def __init__(self):
        self.messages = []
        self.server = None

    async def start(self, host="127.0.0.1", port=0):
        self.server = await asyncio.start_server(self._handle, host, port)
        return self.server

    @property
    def port(self):
        if self.server is None or not self.server.sockets:
            return None
        return self.server.sockets[0].getsockname()[1]

    async def stop(self):
        if self.server:
            self.server.close()
            await self.server.wait_closed()
            self.server = None

    async def _send(self, writer, line):
        writer.write((line + "\r\n").encode())
        await writer.drain()

    async def _handle(self, reader, writer):
        await self._send(writer, "220 fake-smtp ready")
        mail_from = ""
        rcpts = []
        data_lines = []
        in_data = False
        try:
            while True:
                raw = await reader.readline()
                if not raw:
                    return
                line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
                if in_data:
                    if line == ".":
                        self.messages.append(
                            {
                                "mail_from": mail_from,
                                "rcpt_tos": list(rcpts),
                                "data": "\n".join(data_lines),
                            }
                        )
                        data_lines = []
                        in_data = False
                        mail_from = ""
                        rcpts = []
                        await self._send(writer, "250 OK queued")
                    else:
                        data_lines.append(line[1:] if line.startswith("..") else line)
                    continue
                upper = line.upper()
                if upper.startswith(("HELO", "EHLO")):
                    await self._send(writer, "250 fake-smtp")
                elif upper.startswith("MAIL FROM:"):
                    mail_from = line.split(":", 1)[1].strip()
                    await self._send(writer, "250 OK")
                elif upper.startswith("RCPT TO:"):
                    rcpts.append(line.split(":", 1)[1].strip())
                    await self._send(writer, "250 OK")
                elif upper == "DATA":
                    in_data = True
                    await self._send(writer, "354 End data with <CR><LF>.<CR><LF>")
                elif upper == "QUIT":
                    await self._send(writer, "221 Bye")
                    return
                elif upper == "RSET":
                    mail_from = ""
                    rcpts = []
                    data_lines = []
                    await self._send(writer, "250 OK")
                else:
                    await self._send(writer, "502 Command not implemented")
        except (ConnectionError, asyncio.CancelledError):
            return
        finally:
            writer.close()

    def find(self, predicate):
        return [m for m in self.messages if predicate(m)]

    def clear(self):
        self.messages.clear()
