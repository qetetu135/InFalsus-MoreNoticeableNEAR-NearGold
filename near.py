from pathlib import Path
import argparse, hashlib, struct, subprocess, os, io, tempfile
import lz4.block as lz
import texture2ddecoder as dec

relative = Path(
    "infalsus_Data/StreamingAssets/aa/StandaloneWindows64/b829ddb38066c5e1f3a570f3724bdc8b.bundle"
)
original = "3cad062ee38cc7812a95b31f8946fa1944ba9471fb6e8ba56337c5d8b5e43a7a"


def check(ok, msg):
    if not ok:
        raise RuntimeError(msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def unpack(data):
    h = io.BytesIO(data)
    z = h.read(64)
    length, n, m, t = struct.unpack_from(">QIII", z, 30)
    check(length == len(data) and t == 579, "Unexpected UnityFS header")
    s = bytearray(lz.decompress(h.read(n), m))
    h.seek((64 + n + 15) // 16 * 16)
    check(int.from_bytes(s[16:20], "big") == 3, "Unexpected blocks")
    a = bytearray()
    for i in range(3):
        x, y, c = struct.unpack_from(">IIH", s, 20 + i * 10)
        check(c == 3, "Expected LZ4")
        a.extend(lz.decompress(h.read(y), x))
    check(
        h.tell() == len(data)
        and len(a) == 272364
        and b"judgement-03-Near" in a[:10220],
        "Unexpected NEAR resource",
    )
    return bytearray(z), s, a


def pack(z, s, a):
    chunks = []
    off = 0
    for i in range(3):
        x = struct.unpack_from(">I", s, 20 + i * 10)[0]
        chunk = lz.compress(
            bytes(a[off : off + x]), mode="high_compression", store_size=False
        )
        struct.pack_into(">I", s, 24 + i * 10, len(chunk))
        off += x
        chunks.append(chunk)
    table = lz.compress(bytes(s), store_size=False)
    body = table + bytes(-len(table) % 16) + b"".join(chunks)
    struct.pack_into(">QI", z, 30, 64 + len(body), len(table))
    return bytes(z) + body


def normalize(value):
    value = value.strip().removeprefix("#")
    check(
        len(value) == 6 and all(c in "0123456789abcdefABCDEF" for c in value),
        "请输入六位十六进制颜色，例如 #FF6600",
    )
    return value.upper()


def tint(a, rgb, offset=0):
    # BC3 color endpoints only. Keep alpha and selector indices intact.
    for pos in range(offset, len(a), 16):
        for j in (pos + 8, pos + 10):
            v = struct.unpack_from("<H", a, j)[0]
            val = max((v >> 11) / 31, (v >> 5 & 63) / 63, (v & 31) / 31)
            if rgb is None:
                r = min(1, val * 1.21)
                g = val**1.18 * 0.82
                b = val**3 * 0.065
            else:
                r, g, b = (val * channel / 255 for channel in rgb)
            struct.pack_into(
                "<H", a, j, (round(r * 31) << 11) | (round(g * 63) << 5) | round(b * 31)
            )


def build(data, color=None):
    rgb = None
    if color is not None:
        rgb = bytes.fromhex(normalize(color))
    check(sha(data) == original, "Unsupported build. No changes made.")
    z, s, a = unpack(data)
    old = bytes(a)
    tint(a, rgb, 10220)
    result = pack(z, s, a)
    decoded = unpack(result)[2]
    check(
        decoded == a and old[:10220] == decoded[:10220], "Metadata verification failed"
    )

    def pixels(raw):
        return dec.decode_bc3(bytes(raw[10220:]), 512, 512)

    before, after = pixels(old), pixels(decoded)
    check(before[3::4] == after[3::4], "Alpha mismatch")
    if color is not None:
        print("Verified NEAR #" + normalize(color))
        return result
    bright = [
        p for p in range(0, len(after), 4) if after[p + 3] > 200 and after[p + 2] > 210
    ]
    check(
        len(bright) > 500
        and all(after[p + 2] > after[p + 1] > after[p] for p in bright),
        "Color check failed",
    )
    print(
        "Verified gold NEAR. Opaque bright pixels:", len(bright), "bytes:", len(result)
    )
    return result


def replace(path, current, new):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as h:
        tmp = Path(h.name)
        h.write(new)
    try:
        check(
            tmp.read_bytes() == new and path.read_bytes() == current,
            "File changed, stopping",
        )
        os.replace(tmp, path)
        check(path.read_bytes() == new, "Write verification failed")
    finally:
        tmp.unlink(missing_ok=True)


def patch(mode, game, color=None):
    target = game / relative
    backup = target.with_suffix(".bundle.neargold.bak")
    current = target.read_bytes()
    raw = backup.read_bytes() if backup.exists() else current
    gold = build(raw)
    # Remember both colors during a switch so an interrupted update is recoverable.
    state = backup.with_suffix(".colors")
    previous = None
    if current not in (raw, gold):
        if state.exists():
            for line in state.read_text(encoding="ascii").splitlines()[:2]:
                if current == build(raw, normalize(line)):
                    previous = normalize(line)
                    break
        check(previous is not None, "Unknown file. Refusing to overwrite.")
    if mode == "check":
        print(
            "Original"
            if current == raw
            else ("Gold" if current == gold else "#" + previous)
        )
        return
    check(mode in ("restore", "apply"), "Invalid mode")
    new = raw if mode == "restore" else (gold if color is None else build(raw, color))
    if current == new:
        print("Already in requested state.")
        return
    listing = subprocess.check_output(
        ["tasklist", "/FI", "IMAGENAME eq infalsus.exe", "/FO", "CSV"]
    )
    check(b"infalsus.exe" not in listing.lower(), "Exit In Falsus first.")
    if not backup.exists():
        with backup.open("xb") as h:
            h.write(raw)
    check(backup.read_bytes() == raw, "Backup failed")
    if mode == "apply" and color is not None:
        colors = "\n".join(x for x in [normalize(color), previous] if x).encode("ascii")
        if state.exists():
            replace(state, state.read_bytes(), colors)
        else:
            with state.open("xb") as out:
                out.write(colors)
    replace(target, current, new)
    print("OK", mode)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Change the In Falsus NEAR judgment color."
    )
    parser.add_argument("mode", choices=["check", "apply", "restore"])
    parser.add_argument("game", type=Path, help="Folder containing infalsus.exe")
    parser.add_argument("--color", help="Hex RGB for apply, e.g. FF6600")
    args = parser.parse_args()
    try:
        patch(args.mode, args.game, args.color)
    except (OSError, RuntimeError, subprocess.SubprocessError) as e:
        parser.exit(1, f"{e}\n")
