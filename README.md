# 🌸 Kamal AI — Aapka Khud Ka Seekhne Wala AI

**Kamal AI is a self-learning chatbot foundation in Python, built by Raj Kamal / KAMALDNP, Varanasi.**

ChatGPT jaisi dark chat UI, Hindi + English, aur ek aisi AI jo aapke sikhane se seekhti hai.

> **Honest note — Kamal kya NAHI hai:** Ye AGI nahi hai. Ye ek chhota, imaandaar starting point hai — ye sawaal-jawab store karta hai, unhe match karta hai, aapse seekhta hai, aur internet par public jaankari dhoondh sakta hai. Ye insaan ki tarah nahi samajhta, aur jab use nahi pata hota, to wo jhootha jawab banane ke bajay ye kehta hai ki wo seekh raha hai.

## Kamal kya karta hai

1. **Chat karta hai** — ChatGPT jaisi web UI mein, Hindi aur English mein.
2. **Yaad rakhta hai** — Sawaal-jawab SQLite database (`data/kamal.db`) mein store hote hain.
3. **Seekhta hai** — Aap use sikha sakte hain:
   ```
   seekho: varanasi kahan hai ka jawab Varanasi Uttar Pradesh mein hai
   ```
   Phir jab aap wahi sawaal dobara poochhenge, Kamal wahi jawab dega.
4. **Internet search karta hai** — Jab jawab memory mein nahi milta, to Kamal Wikipedia aur DuckDuckGo (koi API key nahi chahiye) par dhoondhta hai.
5. **Na jaane par sach bolta hai** — Agar kahin jawab nahi milta, to Kamal kehta hai:
   > Sir, abhi main seekh raha hoon, dheere-dheere main aapko jawab dena shuru kar dunga. Abhi mere paas data kam hai. Aap mujhe sikha sakte hain - likhiye: seekho: [sawal] ka jawab [jawab] hai

## Kaise chalaye (Run)

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python app.py
# ya shortcut: ./run.sh
```

Phir browser mein kholein: **http://127.0.0.1:5000**

Windows par: `run.bat` double-click karein. Linux/Mac par: `./run.sh`

Sirf ek dependency hai: **Flask**. Baaki sab Python standard library hai. Koi paid API key nahi chahiye.

## Project structure

```
kamal-ai/
├── app.py                  # Flask web server + API (/api/chat, /api/stats)
├── kamal/
│   ├── brain.py            # TF-IDF-like matching + answer flow
│   ├── memory.py           # SQLite storage (Q&A, conversations)
│   ├── teacher.py          # "seekho:" command parser
│   ├── websearch.py        # Wikipedia + DuckDuckGo, no API key
│   ├── seed_data.py        # 32 starter Q&A (Hindi + English)
│   └── config.py           # Settings, threshold, fallback message
├── templates/index.html    # Chat UI
├── static/style.css        # Dark ChatGPT-like style
├── static/app.js           # Chat frontend (plain JS)
├── tests/test_brain.py     # Real tests
├── requirements.txt        # Flask only
├── run.sh / run.bat        # One-command run
└── SETUP.md                # Full setup + GitHub push steps
```

## Kaise sikhaye (How to teach Kamal)

Chat mein likhiye:

```
seekho: python ka creator kaun hai ka jawab Guido van Rossum hai
```

Kamal jawab dega: *"Dhanyavaad Sir! Maine seekh liya..."* — aur agli baar wahi sawaal poochhne par wahi jawab dega.

Seed data mein pehle se 32 sawaal-jawab hain — Python, KAMALDNP, general knowledge.

## Tests

```bash
python -m unittest discover -s tests -v
```

Tests check karte hain: seed data load hota hai, seekha hua fact dobara yaad rehta hai, aur unknown sawaal par exact Hindi fallback aata hai.

## KAMALDNP

- Website: https://kamaldnp.com
- GitHub: https://github.com/rajkamal7404
- Author: Raj Kamal, Varanasi

## License

MIT — koi bhi is code ko use karke apna khud ka AI bana sakta hai. Details: `LICENSE`
