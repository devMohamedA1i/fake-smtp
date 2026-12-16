"""CLI for qa-fake-smtp."""

from __future__ import annotations

import argparse
import asyncio
import json
import smtplib

from . import __version__
from .core import FakeSmtpServer


async def _collect(server):
    smtp = smtplib.SMTP("127.0.0.1", server.port)
    try:
        smtp.sendmail(
            "alice@example.com", ["bob@example.com"], "Subject: Hi\r\n\r\nHello from the demo."
        )
    finally:
        smtp.quit()


def build_parser():
    p = argparse.ArgumentParser(
        prog="qa-fake-smtp", description="Demo capturing a message with the fake SMTP server."
    )
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)

    async def run():
        server = FakeSmtpServer()
        await server.start()
        try:
            await asyncio.to_thread(_collect_sync, server.port)
            await asyncio.sleep(0.05)
            return server.messages
        finally:
            await server.stop()

    def _collect_sync(port):
        smtp = smtplib.SMTP("127.0.0.1", port)
        try:
            smtp.sendmail(
                "alice@example.com", ["bob@example.com"], "Subject: Hi\r\n\r\nHello from the demo."
            )
        finally:
            smtp.quit()

    messages = asyncio.run(run())
    print(json.dumps(messages, indent=2) if args.json else f"captured={len(messages)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
