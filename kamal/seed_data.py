"""Starter knowledge for Kamal AI (20+ Q&A in Hindi + English).

These are seed pairs only. Kamal learns more from its users after
the first run - see kamal/teacher.py.
Each pair is (question, answer).
"""

SEED_QA = [
    ("tum kaun ho", "Main Kamal hoon - KAMALDNP ka seekhne wala AI. Main Python mein bana hoon aur aap mujhe sikha kar aur smart bana sakte hain."),
    ("who are you", "I am Kamal - a self-learning AI built by KAMALDNP in Python. You can teach me new things and I will remember them."),
    ("kamal ai kya hai", "Kamal AI ek self-learning chatbot hai jo Python mein bana hai. Ye sawaal-jawab store karta hai, naye sawaal seekhta hai, aur internet par bhi search kar sakta hai."),
    ("what is kamal ai", "Kamal AI is a self-learning chatbot written in Python. It stores question-answer pairs, learns when you teach it, and can search the internet."),
    ("python kya hai", "Python ek aasan aur powerful programming language hai. Isse website, app, AI aur data analysis sab banta hai. KAMALDNP par aap Python free mein seekh sakte hain."),
    ("what is python", "Python is an easy and powerful programming language used for websites, apps, AI and data analysis. You can learn it free at kamaldnp.com."),
    ("python kaise seekhe", "Roz thoda-thoda practice kijiye: pehle variables aur loops, phir functions, phir chhote projects. KAMALDNP ka Python Zero to Hero course iske liye bana hai - kamaldnp.com par free enrollment hai."),
    ("how to learn python", "Practise a little every day: first variables and loops, then functions, then small projects. The KAMALDNP Python Zero to Hero course on kamaldnp.com is a free way to start."),
    ("kamaldnp kya hai", "KAMALDNP Raj Kamal ki website hai - kamaldnp.com. Yahan Python, web development aur AI Hindi mein free mein sikhaya jata hai."),
    ("what is kamaldnp", "KAMALDNP is Raj Kamal's learning platform at kamaldnp.com, teaching Python, web development and AI in Hindi, free."),
    ("kamaldnp par kaunse course hain", "KAMALDNP par Python Zero to Hero (90-day challenge), HTML/CSS/JavaScript 30 Days Challenge aur AI Prompt Engineering 2027 jaise courses hain. Details kamaldnp.com par hain."),
    ("variable kya hota hai", "Variable ek naam hota hai jisme value store hoti hai, jaise: naam = 'Kamal'. Python mein aapko type likhne ki zaroorat nahi hoti."),
    ("what is a variable", "A variable is a name that stores a value, for example: naam = 'Kamal'. In Python you do not need to declare its type."),
    ("loop kya hota hai", "Loop ek hi kaam ko baar-baar karne ka tarika hai. Python mein 'for' aur 'while' loop hote hain, jaise: for i in range(5): print(i)"),
    ("what is a loop", "A loop repeats the same work many times. Python has 'for' and 'while' loops, for example: for i in range(5): print(i)"),
    ("function kya hota hai", "Function code ka ek reusable block hota hai. Python mein 'def' se banta hai, jaise: def namaste(): print('Namaste')"),
    ("what is a function", "A function is a reusable block of code. In Python it is made with 'def', for example: def namaste(): print('Namaste')"),
    ("list kya hoti hai", "List ek ordered collection hoti hai, jaise: fruits = ['aam', 'kela', 'seb']. Isme items add, remove aur change kiye ja sakte hain."),
    ("what is a list in python", "A list is an ordered collection, for example: fruits = ['mango', 'banana', 'apple']. You can add, remove and change its items."),
    ("ai kya hai", "AI (Artificial Intelligence) ka matlab hai computer ko sikhana ki wo insaan ki tarah soche, seekhe aur faisla le. Machine Learning AI ka ek hissa hai jisme computer data se seekhta hai."),
    ("what is ai", "AI (Artificial Intelligence) means teaching computers to think, learn and decide like humans. Machine learning is the part of AI where computers learn from data."),
    ("machine learning kya hai", "Machine Learning mein computer ko bahut saara data diya jata hai aur wo us data se pattern seekh kar naye data par prediction karta hai. Kamal bhi isi tarah - chhote scale par - aapke diye data se seekhta hai."),
    ("what is machine learning", "In machine learning, a computer is given a lot of data, learns patterns from it, and then predicts on new data. Kamal learns the same way, on a small scale, from the data you give it."),
    ("internet kya hai", "Internet duniya bhar ke computers ko jodne wala ek network hai. Isse aap kuch bhi search kar sakte hain, seekh sakte hain aur baat kar sakte hain."),
    ("bharat ki rajdhani kya hai", "Bharat ki rajdhani New Delhi hai."),
    ("what is the capital of india", "The capital of India is New Delhi."),
    ("hello", "Namaste! Main Kamal hoon. Aap mujhse Python, KAMALDNP ya general knowledge ke baare mein poochh sakte hain."),
    ("namaste", "Namaste! Main Kamal hoon. Aap mujhse kuch bhi poochh sakte hain, aur jo main na jaanu, wo aap mujhe sikha bhi sakte hain."),
    ("tum kaise seekhte ho", "Main aapke diye hue sawaal-jawab ko apne database mein save karke seekhta hoon. Aap likhiye: seekho: [sawal] ka jawab [jawab] hai - aur main use yaad rakh lunga. Internet se bhi main nayi jaankari dhoondh sakta hoon."),
    ("how do you learn", "I learn by saving the question-answer pairs you teach me in my database. Type: seekho: [question] ka jawab [answer] hai - and I will remember it. I can also look up new information on the internet."),
    ("flask kya hai", "Flask Python ka ek halka (lightweight) web framework hai. Isi se Kamal AI ki website bani hai - ye chhota, aasan aur seekhne ke liye best hai."),
    ("what is flask", "Flask is a lightweight Python web framework. Kamal AI's website is built with it - it is small, simple and great for learning."),
]
