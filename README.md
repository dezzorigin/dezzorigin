<div align="center">
  <img src="assets/chat-banner.gif" alt="chat — stop, you're not good at it. but if i stop, i'll never be good." width="100%" />
  <sub>chat-banner.py • running • like a real chat</sub>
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

The GIF above is rendered by `chat-banner.py` — 96 frames @ 8 fps, animated step by step like a real chat: typing dots, then the message types out char by char, then the ticks:

```python
if 8 <= f < 16:                 # Other People is typing...
    draw_dots(d, ...)
elif f >= 16:                   # message types out, char by char
    n = min(len(GREY_MSG), int((f - 16 + 1) * len(GREY_MSG) / 24))
    d.text((x, y), GREY_MSG[:n], font=F_MSG, fill=TEXT)
```

Full script: [`chat-banner.py`](chat-banner.py)

## get in touch

- [LinkedIn](https://www.linkedin.com/in/nabilauliadika/)
- [nabilauliadika.ai.id](https://www.nabilauliadika.ai.id)

<br>

<div align="center">
  <img src="https://raw.githubusercontent.com/dezzorigin/dezzorigin/output/github-contribution-grid-snake-dark.svg" alt="Snake animation" width="100%" />
</div>
