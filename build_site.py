"""
Puts the TALO website (talounion.org) together. GitHub runs this by itself after every change saved to
the main branch, then publishes the result (.github/workflows/publish.yml). To look at it on your own computer:

    python3 build_site.py --serve      then open http://localhost:8000

It copies pages/ into _site/, adds shared/header.html and shared/footer.html to every page, fits the two
forms into their pages, makes the forwarding pages listed in old-addresses.txt, and checks that every link
to another page or file on this site works. If something is wrong it stops and says what, and the website
stays as it was. Never edit _site/: it is made again every time.

--base /talo-website is for the temporary GitHub address, where the site is inside a folder.
"""
import argparse
import functools
import html
import http.server
import os
import re
import shutil
import sys
from urllib.parse import unquote

HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(HERE, 'pages')
OUT = os.path.join(HERE, '_site')
FORMS = ['membership.html', 'fairshare.html']
PARTS = {
    'header': '  <!-- SHARED HEADER: edit shared/header.html -->\n',
    'footer': '  <!-- SHARED FOOTER: edit shared/footer.html -->\n',
}
UNSAFE = re.compile(r'<\s*(script|iframe|frame|object|embed|base|form|link|meta|style)\b|\son\w+\s*=|javascript:', re.I)
# Links that start at the top of this site: href="/...", src="/..." (but not "//other-site")
LINK = re.compile(r'((?:href|src|action|poster)=")(/(?!/)[^"]*)(")')
# The same addresses inside the form scripts
SCRIPT_LINK = re.compile(r"(var \w+_URL = ')(/(?!/)[^']*)(')")


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def sub(s, old, new, count=1):
    n = s.count(old)
    if n != count:
        raise SystemExit('Expected %d of %r, found %d' % (count, old[:70], n))
    return s.replace(old, new)


def embed_page(s):
    # Page background: transparent, so the site page shows around the card.
    s = sub(s, """      margin: 0;
      min-height: 100vh;
      display: grid;
      place-items: center;
      padding: 16px;
      background: var(--bg);""", """      margin: 0;
      padding: 14px 28px 44px;
      background: transparent;""")
    s = sub(s, """      max-width: 700px;
      background: var(--card);""", """      max-width: 700px;
      margin: 0 auto;
      background: var(--card);""")
    s = sub(s, "    @media (max-width: 480px) {\n", "    @media (max-width: 480px) {\n      body { padding: 12px 16px 40px; }\n")

    # Helpers that size the iframe to the form and scroll the page to it.
    s = sub(s, """      var current = 0;
""", """      var current = 0;
      var ready = false;
      // The form lives in an iframe on the site page. These helpers grow and
      // shrink the iframe to fit the form, and scroll the page to the form.
      function getFrame() {
        try { return window.frameElement; } catch (e) { return null; }
      }
      function fitFrame() {
        var f = getFrame();
        if (!f) return;
        // "important" so a site style rule on iframes can't override the height.
        f.style.setProperty('height', (Math.ceil(document.body.getBoundingClientRect().height) + 2) + 'px', 'important');
      }
      function scrollToTop() {
        var f = getFrame();
        if (f) f.scrollIntoView({ behavior: 'smooth', block: 'start' });
        else window.scrollTo({ top: 0, behavior: 'smooth' });
      }
      if (window.ResizeObserver) new ResizeObserver(fitFrame).observe(document.body);
      window.addEventListener('resize', fitFrame);
      window.addEventListener('load', fitFrame);
""")
    # Section changes: scroll the site page (not the iframe) back to the form.
    s = sub(s, """        if (index === total - 1) resizePads();
        window.scrollTo({ top: 0, behavior: 'smooth' });""", """        if (index === total - 1) resizePads();
        if (ready) { fitFrame(); scrollToTop(); }""")
    # Confirmation page.
    s = sub(s, """        document.getElementById('confirmation').hidden = false;
        window.scrollTo({ top: 0, behavior: 'smooth' });""", """        document.getElementById('confirmation').hidden = false;
        scrollToTop();""")
    s = sub(s, """      show(0);
    })();""", """      show(0);
      ready = true;
      fitFrame();
    })();""")
    # The link to the membership form stays on this site. BECK_NOTICE_URL keeps its full address,
    # because the forms show that address as text.
    s = s.replace("var MEMBERSHIP_FORM_URL = 'https://talounion.org/join-talo';", "var MEMBERSHIP_FORM_URL = '/join-talo/';")
    # Links inside the form must open outside the iframe. The fair share form's
    # "membership form here" links replace the whole page with the Join TALO page.
    s = sub(s, "<head>\n", "<head>\n  <base target=\"_blank\">\n")
    s = s.replace('class="membership-link" target="_blank"', 'class="membership-link" target="_top"')
    return s


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def with_shared_parts(text, rel):
    for part, marker in PARTS.items():
        if text.count(marker) != 1:
            raise SystemExit('pages/%s needs this line exactly once:\n%s' % (rel, marker))
        shared = read(os.path.join(HERE, 'shared', part + '.html')).rstrip('\n') + '\n'
        # The header and footer also appear on the two form pages, so they may not hold anything that runs
        # or loads another page there (scripts, frames, on...= actions). Plain text, links and pictures are fine.
        bad = UNSAFE.search(shared)
        if bad:
            raise SystemExit('Not published. shared/%s.html may not contain %r: it would run on the form pages too.' % (part, bad.group(0)))
        if part == 'header':   # marks the page you are on in the menu
            here = 'href="/%s/"' % os.path.dirname(rel)
            shared = shared.replace(here, here + ' aria-current="page"')
        text = text.replace(marker, shared)
    return text


def old_addresses():
    """(old, new) for each line of old-addresses.txt."""
    for n, line in enumerate(read(os.path.join(HERE, 'old-addresses.txt')).splitlines(), 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split()
        if len(parts) != 3 or parts[1] != '->' or not all(re.fullmatch(r'/(?!/)[\w./-]*', p) for p in (parts[0], parts[2])) \
                or '..' in line or not parts[0].strip('/'):
            raise SystemExit('old-addresses.txt line %d should look like:  /old/ -> /new/' % n)
        yield parts[0], parts[2]


def forwarding_page(to):
    to = html.escape(to, quote=True)
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>This page has moved – TALO</title>
  <meta name="robots" content="noindex">
  <meta http-equiv="refresh" content="0; url=%s">
</head>
<body>
  <p>This page has moved. <a href="%s">Go to the new page</a></p>
</body>
</html>
""" % (to, to)


def built_pages():
    for d, _, files in os.walk(OUT):
        for name in sorted(files):
            if name.endswith('.html'):
                yield os.path.join(d, name)


def exists(link):
    path = unquote(link.split('#')[0].split('?')[0])
    if path.endswith('/'):
        path += 'index.html'
    full = os.path.join(OUT, path.lstrip('/'))
    return os.path.isfile(full) or os.path.isfile(os.path.join(full, 'index.html'))


def build(base=''):
    base = base.rstrip('/')
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(PAGES, OUT, ignore=shutil.ignore_patterns('.*'))
    for path in list(built_pages()):
        write(path, with_shared_parts(read(path), os.path.relpath(path, OUT)))
    for name in FORMS:
        write(os.path.join(OUT, 'forms', name), embed_page(read(os.path.join(HERE, 'forms', name))))
    for old, new in old_addresses():
        path = os.path.join(OUT, old.strip('/'), 'index.html')
        if os.path.exists(path):
            raise SystemExit('old-addresses.txt: %s is a page on the site, so it cannot also be forwarded' % old)
        write(path, forwarding_page(new))

    broken = []
    for path in built_pages():
        text = read(path)
        for m in list(LINK.finditer(text)) + list(SCRIPT_LINK.finditer(text)):
            if not exists(m.group(2)):
                broken.append('%s links to %s, which is not on the site' % (os.path.relpath(path, OUT), m.group(2)))
    if broken:
        raise SystemExit('Not published. Broken links:\n  ' + '\n  '.join(sorted(set(broken))))

    if base:   # the temporary address: move every link into the folder, and keep it out of search engines
        for path in built_pages():
            text = read(path)
            text = LINK.sub(lambda m: m.group(1) + base + m.group(2) + m.group(3), text)
            text = SCRIPT_LINK.sub(lambda m: m.group(1) + base + m.group(2) + m.group(3), text)
            text = text.replace('content="0; url=/', 'content="0; url=%s/' % base)
            if 'name="robots"' not in text:
                text = re.sub(r'(<head>\n)', r'\1  <meta name="robots" content="noindex">\n', text, count=1)
            write(path, text)
    return sum(1 for _ in built_pages())


class Preview(http.server.SimpleHTTPRequestHandler):
    def send_error(self, code, message=None, explain=None):
        if code != 404:
            return super().send_error(code, message, explain)
        body = read(os.path.join(OUT, '404.html')).encode()
        self.send_response(404)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='', help='folder the site is in, for the temporary GitHub address')
    ap.add_argument('--serve', action='store_true', help='show the site at http://localhost:8000')
    a = ap.parse_args()
    print('Built %d pages in _site/' % build(a.base))
    if a.serve:
        if a.base:
            sys.exit('--serve shows the site at the top of its address; leave out --base')
        print('Open http://localhost:8000   (Control-C to stop)')
        http.server.ThreadingHTTPServer(('127.0.0.1', 8000), functools.partial(Preview, directory=OUT)).serve_forever()
