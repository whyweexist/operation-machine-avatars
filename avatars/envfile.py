"""Read KEY=VALUE settings files (including Unix and Windows newlines)."""


def parse_env(text):
    out = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        key, separator, value = line.partition("=")
        if not separator or not key.strip():
            continue
        out[key.strip()] = value.strip(' "')
    return out
