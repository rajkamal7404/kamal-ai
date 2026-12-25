# Kamal AI — Setup Guide

## 1. Local par chalana

Requirements: Python 3.10 ya usse naya.

```bash
cd kamal-ai
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python app.py
```

Shortcut: `./run.sh` yehi sab khud kar deta hai (venv banata hai, Flask install karta hai, app chalata hai).

Browser mein kholein: http://127.0.0.1:5000

Windows: `run.bat` par double-click karein.
Linux / Mac: `./run.sh`

Pehli baar chalte hi `data/kamal.db` ban jayega aur 32 seed Q&A load ho jayenge.

## 2. Test karna

```bash
python -m unittest discover -s tests -v
```

Sab tests pass hone chahiye. Agar koi test fail ho, to uska naam aur error note karke code check karein — seed data ya database path galat ho sakta hai.

## 3. Kamal ko sikhana (manual test)

1. App chalayein aur browser mein likhein:
   `seekho: kamal ka favourite rang ka jawab Kamal ka favourite rang gulabi hai`
2. Kamal confirm karega ki usne seekh liya.
3. Phir poochhein: `kamal ka favourite rang kya hai`
4. Kamal ko "gulabi" jawab dena chahiye.

## 4. GitHub par push karna (manual — is repo se push NAHI kiya gaya hai)

```bash
cd kamal-ai
git init
git add .
git commit -m "Kamal AI v0.1 - self-learning Python chatbot"
git branch -M main
git remote add origin https://github.com/rajkamal7404/kamal-ai.git
git push -u origin main
```

Notes:
- `data/` aur `*.db` files `.gitignore` mein hain — wo GitHub par nahi jayengi. Ye sahi hai: har user ka apna data local rahega.
- Push karne se pehle GitHub par `kamal-ai` naam ka **empty public repository** bana lein.
- Agar `remote origin already exists` error aaye, to `git remote -v` se check karein.

## 5. Internet search ke baare mein

- Kamal Wikipedia API aur DuckDuckGo HTML use karta hai — koi API key nahi chahiye.
- Internet na ho, to search silently fail hota hai aur Kamal Hindi fallback deta hai. Ye feature hai, bug nahi.
