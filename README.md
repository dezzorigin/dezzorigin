<div align="center">
  <img src="assets/lakeside.gif" alt="lakeside.py — summer, autumn & winter" width="100%" />
  <sub>lakeside.py • running • 30 fps — after <a href="https://www.tiktok.com/@dwcminh.ascii/video/7714258313965227284">@dwcminh.ascii</a></sub>
</div>

<br>

# hi, i'm nabil

I'm a software engineer and founder. I built Regesit, an event registration platform with QR check-in, and SiBERSIH, an on-demand cleaning service in Banda Aceh. I work as a Software Engineer at Alignerr and lead marketing at MyAgents, an AI agent that writes and sends job applications. My focus is cybersecurity and applied AI.

## what i'm building

- [Regesit](https://regesit.com) — event registration platform with QR check-in
- [SiBERSIH](https://sibersih.net) — on-demand cleaning service in Banda Aceh
- [MyAgents](https://myagents.ai.id) — AI agent that writes and sends job applications
- [Talbiya](https://talbiya.id) — umrah guide app

## pinned

- [rapihword](https://github.com/dezzorigin/rapihword) — rapikan format makalah & skripsi DOCX otomatis, langsung di browser
- [lokakos](https://github.com/dezzorigin/lokakos) — cari kos di Banda Aceh & Aceh Besar lewat peta, 208 kos nyata

## stack

Rust · Python · TypeScript · JavaScript · React · Next.js · Flutter · Java · Go · SQL · Node.js · Docker · Linux · Cloudflare · Supabase · Neo4j · MongoDB

## how the header is made

The GIF above is rendered by `lakeside.py` — a 96×72 coloured-ASCII grid. Same scene, three seasons crossfading summer → autumn → winter → summer, the swing rocking ±4°:

```python
def season_palette(frame):
    s = (frame / 16.0) % 3          # 16 frames per season
    i, frac = int(s), s - int(s)
    cur, nxt = SEASONS[i], SEASONS[(i + 1) % 3]
    if frac > 0.6875:               # last 5 frames: crossfade
        x = (frac - 0.6875) / 0.3125
        x = x * x * (3 - 2 * x)     # smoothstep
        return {k: lerp(PAL[cur][k], PAL[nxt][k], x) for k in PAL[cur]}
    return dict(PAL[cur])

theta = math.radians(4.0) * math.sin(2 * math.pi * frame / FRAMES)
```

Full script: [`lakeside.py`](lakeside.py)

## get in touch

- [LinkedIn](https://www.linkedin.com/in/nabilauliadika/)
- [nabilauliadika.ai.id](https://www.nabilauliadika.ai.id)

<br>

<div align="center">
  <img src="https://raw.githubusercontent.com/dezzorigin/dezzorigin/output/github-contribution-grid-snake-dark.svg" alt="Snake animation" width="100%" />
</div>
