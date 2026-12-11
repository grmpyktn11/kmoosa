# -*- coding: utf-8 -*-
"""Builds the project gallery and one detail page per project.

All the content lives in projects_data.py - edit that, re-run this, and both the
gallery and every detail page regenerate together.
"""
import io, os, sys, html, struct
sys.stdout.reconfigure(encoding='utf-8')

# repo root, whichever directory this is run from
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.dirname(HERE)

from projects_data import PROJECTS

# Teaching tools go last, in their own section of the gallery.
PROJECTS = [p for p in PROJECTS if not p.get('teach')] + [p for p in PROJECTS if p.get('teach')]

# A demo video wins over a still. Drop video/<slug>.mp4 (and video/<slug>.jpg as
# its poster) in and media() picks it up; a project with a `yt` id in
# projects_data.py embeds that YouTube video instead. Otherwise the still in
# img/shots/<slug>.<ext> stands in, and failing that the placeholder.
SHOT_EXTS = ('png', 'gif', 'jpg')


def has_video(p):
    return bool(p.get('yt')) or os.path.exists(os.path.join(OUT, 'video', p['slug'] + '.mp4'))


def media(p):
    """The frame contents for a project. Portrait media is contained rather
    than cropped - the frame is 16:9 and a phone recording would lose most of
    itself to a cover crop."""
    slug, title = p['slug'], html.escape(p['title'].replace('&rsquo;', "'"), quote=True)
    if p.get('yt'):
        return ('<iframe src="https://www.youtube-nocookie.com/embed/%s" title="%s demo" '
                'loading="lazy" allow="accelerometer; encrypted-media; picture-in-picture; fullscreen" '
                'allowfullscreen></iframe>' % (p['yt'], title))
    vid = 'video/%s.mp4' % slug
    if os.path.exists(os.path.join(OUT, vid)):
        poster = 'video/%s.jpg' % slug
        pa = (' poster="%s"' % poster) if os.path.exists(os.path.join(OUT, poster)) else ''
        cls = ' class="tall"' if p.get('tall') else ''
        return ('<video src="%s"%s%s controls muted loop playsinline autoplay preload="metadata" '
                'aria-label="Demo of %s"></video>' % (vid, pa, cls, title))
    for ext in SHOT_EXTS:
        rel = 'img/shots/%s.%s' % (slug, ext)
        if not os.path.exists(os.path.join(OUT, rel)):
            continue
        cls = ' class="tall"' if is_portrait(os.path.join(OUT, rel)) else ''
        return ('<img src="%s" alt="A screenshot of %s" loading="lazy" decoding="async"%s>'
                % (rel, title, cls))
    return '<div class="no-video">VIDEO NOT AVAILABLE :c</div>'


def is_portrait(path):
    """Taller than wide. Read from the file header - no pillow dependency, and
    these are the only three formats in img/shots."""
    try:
        with io.open(path, 'rb') as f:
            head = f.read(32)
        if head[1:4] == b'PNG':
            w, h = struct.unpack('>II', head[16:24])
        elif head[:3] == b'GIF':
            w, h = struct.unpack('<HH', head[6:10])
        else:
            return False          # jpeg: assume landscape, none are portrait today
        return h > w
    except Exception:
        return False

HEAD = '''<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#feeac7" id="tc">
<title>{title} — Khalid Moosa</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@400;600&family=Silkscreen&family=VT323&display=swap" rel="stylesheet">
<link rel="stylesheet" href="site.css">
</head>
<body>

<a class="skip" href="#main">Skip to content</a>
<button class="mode" id="mode" type="button" aria-pressed="false" aria-label="Switch to dark mode">MODE</button>

<div class="wrap">

  <header class="top">
    <a class="home" href="index.html" aria-label="Home">=^ <span class="eye" aria-hidden="true">&#8226;</span>w<span class="eye" aria-hidden="true">&#8226;</span> ^=</a>
    <nav aria-label="Main">
      <a href="resume.html">RESUME</a>
      <a href="projects.html" aria-current="page">PROJECTS</a>
      <a href="about.html">ABOUT</a>
      <a href="https://github.com/grmpyktn11">GITHUB</a>
      <a href="mailto:Khalidmoosa749@gmail.com">CONTACT</a>
    </nav>
  </header>
'''

FOOT = '''
</div>

<script src="site.js"></script>
<script src="transition.js"></script>
<script src="contact.js"></script>
</body>
</html>
'''


def detail(i, p):
    prev = PROJECTS[i - 1]
    nxt = PROJECTS[(i + 1) % len(PROJECTS)]
    rant = '\n'.join('      <p>%s</p>' % para for para in p['rant'].split('\n\n'))
    links = '\n'.join(
        '        <a class="btn" href="%s">%s &rarr;</a>' % (u, l) for l, u in p['links'])
    if not links:
        links = '        <span class="btn is-off">INTERNAL &mdash; NO PUBLIC LINK</span>'
    desc = html.escape(p['blurb'].replace('&rsquo;', "'"), quote=True)

    return HEAD.format(title=p['title'].replace('&rsquo;', "'"), desc=desc) + '''
  <main id="main">

    <a class="back" href="projects.html">&larr; ALL PROJECTS</a>

    <div class="hero" style="view-transition-name:card-{slug}">
      <div class="ico-big" aria-hidden="true">{kao}</div>
      <h1>{title}</h1>
      <div class="meta">{year} &middot; {kind}</div>
      <div class="stack">{stack}</div>
    </div>

    <div class="frame">
      {media}
    </div>

    <section class="rant">
      <h2>NOTES</h2>
{rant}
    </section>

    <div class="btns">
{links}
    </div>

    <nav class="pager" aria-label="Other projects">
      <a href="project-{pslug}.html"><span>&larr; PREV</span>{ptitle}</a>
      <a href="project-{nslug}.html" class="next"><span>NEXT &rarr;</span>{ntitle}</a>
    </nav>

  </main>

  <footer class="foot">
    <a href="projects.html">ALL PROJECTS</a> &middot;
    <a href="index.html">HOME</a> &middot;
    <a href="mailto:Khalidmoosa749@gmail.com">KHALIDMOOSA749@GMAIL.COM</a>
  </footer>
'''.format(slug=p['slug'], media=media(p), kao=p['kao'], title=p['title'], year=p['year'],
           kind=p['kind'], stack=p['stack'], rant=rant, links=links,
           pslug=prev['slug'], ptitle=prev['title'],
           nslug=nxt['slug'], ntitle=nxt['title']) + FOOT


def tile(p):
    return '''      <a class="tile" href="project-{slug}.html" style="view-transition-name:card-{slug}">
        <div class="ico" aria-hidden="true">{kao}</div>
        <h3>{title}</h3>
        <div class="yr">{year} &middot; {kind}{demo}</div>
        <div class="stack">{stack}</div>
        <p>{blurb}</p>
        <div class="go">OPEN &rarr;</div>
      </a>'''.format(demo=' <span class="demo">&#9654; DEMO</span>' if has_video(p) else '', **p)


def gallery():
    main = '\n\n'.join(tile(p) for p in PROJECTS if not p.get('teach'))
    teach = [p for p in PROJECTS if p.get('teach')]
    if not teach:
        return main
    return (main + '''

    </div>

    <h2>TEACHING TOOLS</h2>
    <p class="small">Small demos I built to teach friends and classmates how things work.</p>

    <div class="grid">

''' + '\n\n'.join(tile(p) for p in teach))


# ---- write the detail pages ----
for i, p in enumerate(PROJECTS):
    io.open(os.path.join(OUT, 'project-%s.html' % p['slug']), 'w',
            encoding='utf-8').write(detail(i, p))

# ---- splice the regenerated tiles into the gallery ----
gpath = os.path.join(OUT, 'projects.html')
g = io.open(gpath, encoding='utf-8').read()
start = g.index('<div class="grid">') + len('<div class="grid">')
end = g.rindex('    </div>\n\n  </main>')
g = g[:start] + '\n\n' + gallery() + '\n\n' + g[end:]
io.open(gpath, 'w', encoding='utf-8').write(g)

print('wrote %d detail pages + gallery' % len(PROJECTS))
