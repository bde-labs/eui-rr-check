import os
import sys


def check_bytes(data: bytes) -> tuple:
    """Return the exit code and stdout bytes for one saved line."""
    def error(code: str) -> tuple:
        return 1, ("error " + code + "\n").encode("ascii")

    if len(data) > 4096:
        return error("too-long")
    if b"\x00" in data:
        return error("bad-encoding")
    try:
        line = data.decode("utf-8")
    except UnicodeDecodeError:
        return error("bad-encoding")
    if line.startswith("\ufeff"):
        return error("bad-shape")
    if line.endswith("\r\n"):
        line = line[:-2]
    elif line.endswith("\n"):
        line = line[:-1]
    if "\n" in line or "\r" in line:
        return error("bad-shape")
    tokens = line.replace("\t", " ").strip(" ").split(" ")
    tokens = [token for token in tokens if token]

    def type_token(token: str) -> bool:
        return token.isascii() and token.lower() in ("eui48", "eui64")

    if not tokens or len(tokens) > 2 or (len(tokens) == 1 and type_token(tokens[0])):
        return error("bad-shape")
    if len(tokens) == 2 and not type_token(tokens[0]):
        return error("bad-type")
    address = tokens[-1]
    if ":" in address or "." in address:
        return error("bad-separator")
    fields = address.split("-")
    counts = (6, 8) if len(tokens) == 1 else (6,) if tokens[0].lower() == "eui48" else (8,)
    if len(fields) not in counts:
        return error("bad-count")
    digits = "0123456789abcdefABCDEF"
    if any(len(field) != 2 or any(char not in digits for char in field) for field in fields):
        return error("bad-digit")
    return 0, b""


def main() -> int:
    if len(sys.argv) != 2:
        sys.stderr.write("usage\n")
        return 2
    fd = None
    try:
        fd = os.open(sys.argv[1], os.O_RDONLY)
        data = b""
        while len(data) < 4097:
            chunk = os.read(fd, 4097 - len(data))
            if not chunk:
                break
            data += chunk
    except OSError:
        sys.stderr.write("unreadable\n")
        return 2
    finally:
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass
    code, output = check_bytes(data)
    sys.stdout.buffer.write(output)
    return code


if __name__ == "__main__":
    sys.exit(main())
