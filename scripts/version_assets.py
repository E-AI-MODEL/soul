"""Fingerprint local CSS/JS entrypoints in generated HTML, without modifying source bytes."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit, urlunsplit

ASSET_SUFFIXES = {'.css', '.js'}
# Preserve original tag syntax, attribute quoting, whitespace and unrelated markup.
ATTRIBUTE = re.compile(r'''(?P<prefix>\s(?P<name>[^\s=/>]+)\s*=\s*)(?:(?P<quote>["'])(?P<quoted>.*?)(?P=quote)|(?P<bare>[^\s>]+))''', re.I | re.S)


def version_assets(dist: Path) -> dict[str, str]:
    dist = dist.resolve()
    fingerprints: dict[str, str] = {}

    def version_url(value: str, html: Path) -> str:
        parsed = urlsplit(value)
        if parsed.scheme or parsed.netloc or not parsed.path:
            return value
        local_path = unquote(parsed.path)
        source = (dist / local_path.lstrip('/') if local_path.startswith('/') else html.parent / local_path).resolve()
        if not source.is_relative_to(dist) or source.suffix.lower() not in ASSET_SUFFIXES:
            return value
        if not source.is_file():
            raise ValueError(f'Missing executable/style asset: {html.relative_to(dist)} -> {value}')
        data = source.read_bytes()
        digest = sha256(data).hexdigest()
        # Do not generate a second fingerprint if a generated document is already versioned.
        if source.stem.endswith('.' + digest):
            return value
        fingerprint = source.with_name(f'{source.stem}.{digest}{source.suffix}')
        if fingerprint.exists() and fingerprint.read_bytes() != data:
            raise ValueError(f'Fingerprint collision: {fingerprint.relative_to(dist)}')
        if not fingerprint.exists():
            fingerprint.write_bytes(data)
        fingerprints[source.relative_to(dist).as_posix()] = fingerprint.relative_to(dist).as_posix()
        suffix = Path(parsed.path).suffix
        versioned_path = parsed.path[:-len(suffix)] + '.' + digest + suffix
        return urlunsplit(('', '', versioned_path, parsed.query, parsed.fragment))

    class EntryPoints(HTMLParser):
        def __init__(self, source: str, html: Path):
            super().__init__(convert_charrefs=False)
            self.source, self.html = source, html
            self.offsets = [0]
            for i, char in enumerate(source):
                if char == '\n':
                    self.offsets.append(i + 1)
            self.replacements = []

        def handle_starttag(self, tag, attrs):
            if tag.lower() not in ('link', 'script'):
                return
            text = self.get_starttag_text()
            line, column = self.getpos()
            start = self.offsets[line - 1] + column

            def rewrite(match):
                quote = match.group('quote') or ''
                value = match.group('quoted') if quote else match.group('bare')
                # Restrict script src and link href; don't touch unrelated attributes.
                attribute = match.group('name').lower()
                if (tag == 'script' and attribute != 'src') or (tag == 'link' and attribute != 'href'):
                    return match.group(0)
                return match.group('prefix') + quote + version_url(value, self.html) + quote

            changed = ATTRIBUTE.sub(rewrite, text)
            if changed != text:
                self.replacements.append((start, start + len(text), changed))

        handle_startendtag = handle_starttag

    for html in sorted(dist.rglob('*.html')):
        # Preserve source line endings; only local entrypoint URL bytes change.
        source = html.read_bytes().decode('utf-8')
        parser = EntryPoints(source, html)
        parser.feed(source)
        parser.close()
        for start, end, changed in reversed(parser.replacements):
            source = source[:start] + changed + source[end:]
        if parser.replacements:
            html.write_bytes(source.encode('utf-8'))
    return fingerprints


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    result = version_assets(root / 'dist')
    print(f'Fingerprinted {len(result)} CSS/JS entrypoints')
