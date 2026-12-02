"""Generate the fork-only web UI header from the unchanged upstream source."""
import gzip
from pathlib import Path


def render(source):
    return (source
            .replace("github.com/giovi321/clawdmeter-daemon", "github.com/aleqcodes/codexmeter-daemon")
            .replace("clawdmeter-daemon", "codexmeter-daemon")
            .replace("clawdmeter daemon", "CodexMeter daemon")
            .replace("Clawdmeter", "CodexMeter")
            .replace("Claude usage", "Codex usage"))


def generate(root, out):
    source = (root / "src" / "webui.html").read_text(encoding="utf-8")
    raw = render(source).encode("utf-8")
    blob = gzip.compress(raw, compresslevel=9, mtime=0)
    lines = ["// Generated fork-only UI; do not edit.\n#pragma once\n#include <Arduino.h>\n",
             "static const uint8_t WEBUI_HTML_GZ[] PROGMEM = {\n"]
    for i in range(0, len(blob), 16):
        lines.append("  " + ", ".join(f"0x{b:02x}" for b in blob[i:i+16]) + ",\n")
    lines.append("};\nstatic const size_t WEBUI_HTML_GZ_LEN = sizeof(WEBUI_HTML_GZ);\n")
    out.mkdir(parents=True, exist_ok=True)
    path = out / "aleq_webui.h"
    content = "".join(lines)
    if not path.exists() or path.read_text(encoding="utf-8") != content:
        path.write_text(content, encoding="utf-8", newline="\n")


# SCons injects Import only when invoked as a PlatformIO pre-script.
Import("env")
root = Path(env.subst("$PROJECT_DIR"))
out = Path(env.subst("$BUILD_DIR")) / "aleq_generated"
generate(root, out)
env.Append(CPPPATH=[str(out)])
