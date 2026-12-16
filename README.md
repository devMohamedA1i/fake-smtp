# qa-fake-smtp

In-process async SMTP capture server for asserting transactional emails in integration tests. Written in Python for property testing, fuzzing, and load simulation, it runs locally and its test suite is fully testable offline.

## Problem

Email assertions need a real SMTP conversation without a real mailbox. This asyncio server speaks enough SMTP (HELO/MAIL/RCPT/DATA) to capture messages from real clients like `smtplib`.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Run the capture demo:

```bash
qa-fake-smtp --json
```

3. Python API:

```bash
python3 -c "import asyncio; from qa_fake_smtp import FakeSmtpServer; print(asyncio.run(FakeSmtpServer().start()))"
```

## Architecture

The server greets with 220, accepts MAIL FROM/RCPT TO, collects DATA until the lone-dot terminator (un-dot-stuffing leading double dots), and stores `{mail_from, rcpt_tos, data}`. `find`/`clear` support assertions.

## Usage

```python
from qa_fake_smtp import FakeSmtpServer

server = FakeSmtpServer()
await server.start()  # server.port
```

CLI flags: `--json` (demo send + captured messages).

## License

Apache-2.0. See [LICENSE](LICENSE).
