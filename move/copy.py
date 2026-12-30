"""Copies the published site into ./public so Firebase Hosting can serve it."""
import html, os, re, sys, urllib.error, urllib.parse as U, urllib.request as R
BASE = sys.argv[1].rstrip("/")
OUT = "public"
EXT = r"jpe?g|png|webp|avif|gif|svg|ico|woff2?|ttf|otf|mp4|webm|css|m?js|json|pdf|xml|txt|webmanifest|vcf|ics"
HOSTS = (U.urlsplit(BASE).netloc, "movesummit.ge", "www.movesummit.ge")
def decode_img(m):
    q = U.parse_qs(U.urlsplit(html.unescape(m.group(0))).query)
    return q.get("url", [m.group(0)])[0]
def links(text, here):
    found = re.findall(r"""(?:href|src|poster)=["']?([^"'\s>]+)""", text)
    for s in re.findall(r'srcset="([^"]+)"', text): found += [p.split()[0] for p in s.split(",") if p.split()]
    found += re.findall(r"url\(\s*['\"]?([^'\")]+)", text)
    found += re.findall(rf"""["'`(]((?:\.{{0,2}}/)?[\w@%./-]+\.(?:{EXT}))["'`)?]""", text)
    for f in found:
        f = html.unescape(f)
        if f.startswith(("data:", "mailto:", "tel:", "#", "javascript:")): continue
        u = U.urlsplit(U.urljoin(here, f))
        if u.scheme in ("http", "https") and u.netloc in HOSTS and "/.netlify/" not in u.path and "${" not in u.path: yield u.path or "/"
todo, seen, ok, bad = ["/", "/en/", "/2026/", "/2026/en/", "/2026/agenda", "/2026/press", "/2026/privacy", "/404.html", "/robots.txt", "/sitemap.xml", "/favicon.ico"], set(), 0, []
while todo:
    p = todo.pop(0)
    if p in seen or len(seen) > 5000: continue
    seen.add(p)
    try:
        with R.urlopen(R.Request(BASE + U.quote(U.unquote(p)), headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
            data, kind, final = r.read(), r.headers.get_content_type(), r.geturl()
    except Exception as e:
        bad.append(f"{p} ({getattr(e, 'code', e)})"); continue
    path = U.unquote(U.urlsplit(final).path)
    if kind == "text/html":
        file = path + "index.html" if path.endswith("/") else path if path.endswith(".html") else path + ".html"
    else: file = path
    if ".." in file.split("/"): continue
    if kind.startswith("text/") or "javascript" in kind or "json" in kind or "xml" in kind:
        t = data.decode("utf-8", "replace")
        t = re.sub(r"(?:https?://[\w.-]+)?/\.netlify/images\?[^\"'\s)<>,]+", decode_img, t)
        todo += [x for x in links(t, BASE + path) if x not in seen]
        data = t.encode()
    full = OUT + "/" + file.lstrip("/")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "wb").write(data); ok += 1
    if ok % 50 == 0: print("  ...", ok, flush=True)
for a, b in (("index.html", "_home.txt"), ("2026/index.html", "_2026.txt")):
    if os.path.exists(f"{OUT}/{a}"): open(f"{OUT}/{b}", "wb").write(open(f"{OUT}/{a}", "rb").read())
photos = sum(len([f for f in fs if f.lower().endswith((".jpg", ".jpeg", ".webp", ".png", ".avif"))]) for _, _, fs in os.walk(OUT))
print(f"COPIED: {ok} files, {photos} images. NOT FOUND: {len(bad)}")
for b in bad[:15]: print("  -", b)
if not all(os.path.exists(f"{OUT}/{f}") for f in ("index.html", "2026/index.html")): sys.exit("STOP: main pages are missing")
