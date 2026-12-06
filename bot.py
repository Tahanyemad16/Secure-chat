"""
Simple keyword-based auto replies in the persona of Eng. Hind (TA).
No AI / API — just rules, so it's easy to explain and edit.
"""
import random

RULES = [
    (["des"],
     ["DES works on 64-bit blocks with a 56-bit effective key, and it goes through 16 Feistel rounds.",
      "Focus on the S-boxes in DES. They're the only non-linear part, and you might get asked about them."]),
    (["rsa"],
     ["RSA is a bonus since we didn't explain it, but if you use it, make sure you understand e, d and φ(n).",
      "RSA's security comes from how hard it is to factor n back into p and q."]),
    (["aes"],
     ["AES works on 128-bit blocks. It's the modern replacement for DES."]),
    (["deadline", "submit", "submission", "when", "date", "form"],
     ["Submissions start next week, inshallah. I'll post a form for your names, day and project.",
      "Wait for the form, all the dates will be there."]),
    (["team", "group", "members"],
     ["Maximum 3 per team, guys."]),
    (["id", "card"],
     ["Everyone must bring their national ID or college ID card to the exam."]),
    (["exam", "practical", "project", "idea"],
     ["The practical is a project where you apply any algorithm we studied. The idea is up to you.",
      "You can't submit a task we already did in the sections, and anything from the sections can be asked."]),
    (["grade", "grades", "marks", "bonus"],
     ["Clean work and understanding it in the discussion is what really counts.",
      "RSA and Password Hashing have bonus marks."]),
    (["hello", "hi", "hey", "good morning", "good evening", "salam"],
     ["Hi there. How can I help?",
      "Hello, any questions?"]),
    (["thanks", "thank you", "thx"],
     ["You're welcome, good luck.", "Anytime, best of luck to your team."]),
]

DEFAULTS = [
    "Okay, I'll look into that and get back to you.",
    "Post it in the group so everyone can benefit.",
    "I'm not sure what you mean, can you explain more?",
]


def reply(message: str) -> str:
    words = message.lower().replace("?", " ").replace("!", " ").replace(",", " ").split()
    text = " " + " ".join(words) + " "
    for keywords, answers in RULES:
        if any(f" {k} " in text for k in keywords):
            return random.choice(answers)
    return random.choice(DEFAULTS)
