#!/usr/bin/env python3
"""Build the static profile page. Usage: build_site.py <docs-dir>

Writes index.html (with the pixel skyline inlined as SVG) and favicon.svg.
The stylesheet is hand-written in style.css next to it.
"""
import sys
from pathlib import Path

U = 4                      # one "pixel" in the hero art
W, H = 240, 112            # art size in pixels (960 x 448 viewBox)
SKY_BANDS = 6              # stepped sky bands
GROUND = H                 # buildings run to the bottom edge


def lcg(seed):
    while True:
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        yield seed


def rect(x, y, w, h, cls):
    return f'<rect class="{cls}" x="{x * U}" y="{y * U}" width="{w * U}" height="{h * U}"/>'


def sky():
    """Stepped bands with a two-row checkerboard dither where each band meets the next."""
    out = []
    band_h = GROUND // SKY_BANDS + 1
    for i in range(SKY_BANDS):
        top = i * band_h
        out.append(rect(0, top, W, band_h, f"s{i}"))
        if i < SKY_BANDS - 1:
            y = top + band_h
            for row in range(2):
                start = (row % 2)
                for x in range(start, W, 2):
                    out.append(rect(x, y - 1 + row, 1, 1, f"s{i + 1}" if row == 0 else f"s{i}"))
    return "".join(out)


def stars():
    out, r = [], lcg(5)
    for _ in range(34):
        x = W * 55 // 100 + next(r) % (W * 45 // 100)   # right side only, clear of the headline
        y = 14 + next(r) % 26
        out.append(rect(x, y, 1, 1, "star"))
    return "".join(out)


def skyline():
    out, r = [], lcg(23)
    x = 0
    while x < W:
        bw = 9 + next(r) % 12
        bh = 6 + next(r) % 20
        top = GROUND - bh
        cls = "b1" if (x // 7) % 2 else "b2"
        out.append(rect(x, top, min(bw, W - x), bh, cls))
        # windows: sparse, lit ones are warm
        for wy in range(top + 3, GROUND - 3, 5):
            for wx in range(x + 2, min(x + bw - 3, W - 2), 4):
                v = next(r) % 100
                if v < 14:
                    out.append(rect(wx, wy, 2, 2, "win"))
                elif v < 30:
                    out.append(rect(wx, wy, 2, 2, "dim"))
        x += bw
    return "".join(out)


def hero_svg():
    return (f'<svg class="sky" viewBox="0 0 {W * U} {H * U}" preserveAspectRatio="xMidYMax slice" '
            f'shape-rendering="crispEdges" aria-hidden="true" focusable="false">'
            f'{sky()}{stars()}{skyline()}</svg>')


FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" shape-rendering="crispEdges">'
           '<rect width="16" height="16" fill="#161b33"/>'
           '<rect x="2" y="9" width="3" height="5" fill="#2a3366"/><rect x="6" y="6" width="4" height="8" fill="#3a4580"/>'
           '<rect x="11" y="8" width="3" height="6" fill="#2a3366"/>'
           '<rect x="7" y="8" width="1" height="1" fill="#f3d9a4"/><rect x="8" y="11" width="1" height="1" fill="#f3d9a4"/>'
           '<rect x="3" y="11" width="1" height="1" fill="#7fd1c1"/>'
           '<rect x="2" y="3" width="1" height="1" fill="#eef0f8"/><rect x="12" y="2" width="1" height="1" fill="#eef0f8"/>'
           '</svg>')

PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Tim Finch · AI deployment engineer</title>
  <meta name="description" content="I help teams put AI to work, safely. Recent projects, how I work, and how to get in touch.">
  <meta name="color-scheme" content="dark light">
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="preload" href="fonts/PixelifySans.ttf" as="font" type="font/ttf" crossorigin>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header class="hero">
    @@SKY@@
    <nav class="top" aria-label="Main">
      <a class="mark" href="#top">Tim Finch</a>
      <ul>
        <li><a href="#work">Work</a></li>
        <li><a href="#how">How I work</a></li>
        <li><a href="#hello">Say hello</a></li>
      </ul>
    </nav>
    <div class="hero-copy" id="top">
      <h1>Hi, I&rsquo;m Tim. I help teams put AI to work, safely.</h1>
      <p class="lede">I build the tools, checks and review screens that let a team trust what an AI assistant does.</p>
      <p class="actions">
        <a class="btn primary" href="#work">See recent work</a>
        <a class="btn" href="https://www.linkedin.com/in/tim-finch00/">Say hello on LinkedIn</a>
      </p>
    </div>
  </header>

  <main>
    <section class="block" aria-labelledby="what">
      <h2 id="what">Making AI something you can rely on</h2>
      <div class="prose">
        <p>AI assistants can already write, search, summarize and take actions. What is still hard is trusting them with real work.</p>
        <p>That is the part I build. I connect the AI to the right data and tools, add checks that catch mistakes, and make screens where a person can see what happened and decide what happens next.</p>
        <p>You do not need to be technical to follow along. I explain things in plain words, and for those who want the detail, the code is there to read.</p>
      </div>
    </section>

    <section class="block" id="work" aria-labelledby="work-h">
      <h2 id="work-h">Recent work</h2>
      <p class="intro">Five projects, each with a short plain-English summary first and the technical detail after.</p>
      <ol class="projects">
        <li class="project">
          <div class="meta">
            <h3>Nereid</h3>
            <p class="tag">Technical preview</p>
          </div>
          <div class="body">
            <p>AI assistants can now write code, but who checks their work? Nereid takes a task from a team&rsquo;s to-do list, lets an AI assistant do it, and hands back a clear report: what it planned, what it changed, how it was tested, and what could go wrong. A person reads it and decides. Nereid never approves anything on its own.</p>
            <p class="stack">TypeScript, Next.js, Postgres. The code is private for now.</p>
          </div>
        </li>
        <li class="project">
          <div class="meta">
            <h3><a href="https://eval-kit-chi.vercel.app">EvalKit</a></h3>
            <p class="tag">Live demo</p>
          </div>
          <div class="body">
            <p>When you change the instructions you give an AI, how do you know it did not get worse? EvalKit runs your AI through a set of test questions and shows what improved and what broke, before your customers find out.</p>
            <p class="stack">Python.</p>
          </div>
        </li>
        <li class="project">
          <div class="meta">
            <h3><a href="https://github.com/Peippo1/CityScope">CityScope</a></h3>
            <p class="tag">Public code</p>
          </div>
          <div class="body">
            <p>Plan a cycling or running route in London and find the good bits along the way: coffee, food, water refills and toilets. Every suggestion comes from real map data, not guesswork.</p>
            <p class="stack">Python, Gemini, MCP, Google Cloud.</p>
          </div>
        </li>
        <li class="project">
          <div class="meta">
            <h3><a href="https://github.com/Peippo1/CreatorOS">CreatorOS</a></h3>
            <p class="tag">Public code</p>
          </div>
          <div class="body">
            <p>Give it a video transcript or some research and it hands a creator a growth plan: who the audience is, what to try next, and how to reuse what they have already made.</p>
            <p class="stack">TypeScript, React, AI agents.</p>
          </div>
        </li>
        <li class="project">
          <div class="meta">
            <h3><a href="https://github.com/Peippo1/creatorkit-ai">CreatorKit AI</a></h3>
            <p class="tag">Public code</p>
          </div>
          <div class="body">
            <p>Paste in a draft post or idea before you publish. It tells you what works, what does not, and how to make it better.</p>
            <p class="stack">Python, FastAPI.</p>
          </div>
        </li>
      </ol>
    </section>

    <section class="block" id="how" aria-labelledby="how-h">
      <h2 id="how-h">How I work</h2>
      <dl class="principles">
        <div><dt>Start with a real problem.</dt><dd>I begin with how people actually work today, then add AI where it helps.</dd></div>
        <div><dt>Show my reasoning.</dt><dd>Choices and trade-offs are out in the open, so nothing is a black box.</dd></div>
        <div><dt>Check the AI&rsquo;s work.</dt><dd>Tests and guardrails catch mistakes before they reach people.</dd></div>
        <div><dt>Keep people in charge.</dt><dd>Private data stays private, and a human approves what matters.</dd></div>
        <div><dt>Start small.</dt><dd>Ship something that works, learn from it, then make it sturdier.</dd></div>
      </dl>
    </section>

    <section class="block" aria-labelledby="tools-h">
      <h2 id="tools-h">What I build with</h2>
      <dl class="tools">
        <div><dt>AI</dt><dd>OpenAI APIs, Gemini, LangChain, and AI agents (assistants that can take steps on their own)</dd></div>
        <div><dt>Apps and back-end</dt><dd>TypeScript, React, Next.js, SwiftUI, Python, FastAPI, Node.js</dd></div>
        <div><dt>Data and delivery</dt><dd>SQL, Postgres, BigQuery, DuckDB, Spark, Streamlit, Docker, GitHub Actions</dd></div>
      </dl>
    </section>

    <section class="block hello" id="hello" aria-labelledby="hello-h">
      <h2 id="hello-h">Say hello</h2>
      <p class="intro">Want to talk about putting AI to work in your team, or just swap ideas? I would love to hear from you.</p>
      <p class="actions">
        <a class="btn primary" href="https://www.linkedin.com/in/tim-finch00/">LinkedIn</a>
        <a class="btn" href="https://tfinch.dev/">Portfolio</a>
        <a class="btn" href="https://github.com/Peippo1">GitHub</a>
        <a class="btn" href="https://finchworksstudio.lemonsqueezy.com">FinchWorks Studio</a>
      </p>
    </section>
  </main>

  <footer>
    <p>Building in public, one useful system at a time.</p>
    <p class="fine">Set in Pixelify Sans and Atkinson Hyperlegible Next, both under the SIL Open Font License.</p>
  </footer>
</body>
</html>
"""


def main():
    out = Path(sys.argv[1])
    (out / "index.html").write_text(PAGE.replace("@@SKY@@", hero_svg()))
    (out / "favicon.svg").write_text(FAVICON)


if __name__ == "__main__":
    main()
