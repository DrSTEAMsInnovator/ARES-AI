import ast
import json
import operator
import random
import re
import string
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from datetime import datetime

# ==================================================
# ARES 1.0 (STANDARD) — GPA LABS / INT STUDIOS INC.
# Tiers: Flash (Speed) | Planck (Size) | Aqua (Strength) | Standard (Quality)
# Zero External Files | Live Wikipedia & DuckDuckGo Search | Dynamic Stages
# ==================================================
CONFIG = {
    "MODEL": "ARES-1.0",
    "MODE": "Standard",
    "SPEED_TIER": "Flash",
    "SIZE_TIER": "Planck",
    "STRENGTH_TIER": "Aqua",
    "QUALITY_TIER": "Standard",
    "MIN_CONFIDENCE": 0.32,
    "WEB_SEARCH": True,
    "MAX_WORDS": 75,
    "SHOW_STAGES": True,
    "STAGE_DELAY": 0.22
}

PREFIXES = (
    "υπερ", "αντι", "αμφι", "παρα", "περι", "μετα", "κατα", "προς",
    "ανα", "απο", "δια", "εισ", "επι", "προ", "συν", "υπο", "εκ", "εξ", "εν"
)
SUFFIXES = (
    "ουμαστε", "ομαστε", "ουμε", "αμε", "ετε", "ατε", "ουν", "αν",
    "εις", "ει", "ες", "ος", "ης", "ας", "ου", "ων", "ους",
    "μα", "ση", "ξη", "ψη", "ω", "α", "η", "ι", "ο"
)
IRREGULARS = {
    "καν": "καν", "εκαν": "καν", "ειπ": "λεγ", "λε": "λεγ",
    "πηγ": "πηγαιν", "παω": "πηγαιν", "παμε": "πηγαιν",
    "ηρθ": "ερχ", "ερχ": "ερχ", "ειδ": "βλεπ", "βλεπ": "βλεπ",
    "φαγ": "τρω", "τρω": "τρω"
}

STOP_WORDS = {
    "ο", "η", "το", "οι", "τα", "του", "της", "των", "τον", "την", "τους", "τις",
    "και", "με", "σε", "για", "απο", "που", "πως", "τι", "να", "θα", "δεν",
    "ειναι", "ειμαι", "μου", "σου", "ενα", "μια", "στην", "στον", "στο", "στα",
    "μας", "σας", "ψαξε", "βρεσ", "πεσ", "λεγε", "εξηγησε", "αναλυσε", "ξερεισ",
    "γνωριζεισ", "θελω", "μαθε", "συντομα", "αναλυτικα", "απλα", "λογια", "παρακαλω",
    "ποιοσ", "ποια", "ποιο", "ποιοι", "ποιεσ", "ηταν", "ειν"
}

KNOWLEDGE_BASE = [
    ("γεια σου χαρα καλημερα καλησπερα hello hi", "Γεια σου! 👋 Είμαι το ARES 1.0 (GPA Labs). Πώς μπορώ να σε βοηθήσω σήμερα;"),
    ("τι κανεισ πωσ εισαι τι νεα", "Λειτουργώ σε Flash ταχύτητα! ⚡ Εσύ πώς τα πας;"),
    ("τι κανουμε", "Χτίζουμε έξυπνα συστήματα στο GPA Labs! 💻 Εσύ τι όρεξη έχεις;"),
    ("καλα ειμαι μια χαρα ολα καλα τελεια", "Πολύ χαίρομαι! ✨ Πες μου τι θα ήθελες να ψάξουμε ή να κάνουμε."),
    ("ποιοσ εισαι τι εισαι", "Είμαι το ARES 1.0 — το πρώτο μοντέλο AI της GPA Labs (INT Studios Inc.). Τρέχω αυτόνομα χωρίς εξωτερικά αρχεία και ψάχνω live στο Internet (Wikipedia & DuckDuckGo)!"),
    ("πωσ σε λενε ονομα", "Με λένε ARES 1.0! 🤖 Εσένα πώς σε λένε;"),
    ("tiers κατηγοριεσ δυνατοτητεσ", "Τα Tiers μου είναι: Speed: Flash | Size: Planck | Strength: Aqua | Quality: Standard."),
    ("βοηθεια help τι μπορεισ να κανεισ", "Μπορώ να ψάχνω live σε Wikipedia & DuckDuckGo, να θυμάμαι το όνομά σου, να λύνω μαθηματικά, να ρίχνω ζάρι/νόμισμα, να φτιάχνω κωδικούς και να κρατώ σημειώσεις!"),
    ("αστειο γελιο ανεκδοτο", "Γιατί οι προγραμματιστές μπερδεύουν το Halloween με τα Χριστούγεννα; Επειδή Oct 31 == Dec 25! 😂"),
    ("κουραστηκα κουραση νυσταζω υπνοσ", "Κάνε ένα μικρό διάλειμμα και πιες λίγο νερό. Η ξεκούραση είναι απαραίτητη! 💧"),
    ("ευχαριστω σε ευχαριστω θενκσ thanks", "Παρακαλώ! 🙌 Πάντα στη διάθεσή σου."),
    ("αντιο τα λεμε φευγω καληνυχτα bye", "Τα λέμε σύντομα! 👋 Να προσέχεις!")
]

SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}


def normalize(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = text.replace("ς", "σ")
    text = "".join(
        c for c in unicodedata.normalize("NFD", text.lower())
        if unicodedata.category(c) != "Mn"
    )
    text = re.sub(r"[^α-ωa-z0-9\s\+\-\*\/\%\(\)\.\:\^\=\?]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def clean_search_query(raw: str) -> str:
    text = re.sub(r"\([^)]*\)", "", raw)
    norm = normalize(text)
    norm = re.sub(
        r"^(?:για\s+)?(?:θελω να μου πεισ|πεσ μου|πεσ|τι ειναι|ποιοσ ειναι|ποια ειναι|ποιο ειναι|ποιοσ ηταν|ποια ηταν|εξηγησε μου|εξηγησε|ψαξε|βρεσ|ξερεισ|γνωριζεισ|μαθε μου)\s+(?:για\s+|την\s+|τον\s+|το\s+|τα\s+|τουσ\s+|τισ\s+)*",
        "",
        norm
    ).strip()
    norm = re.split(r"(?:με απλα λογια|συντομα|αναλυτικα|χωρισ πολλα|σε παρακαλω|παρακαλω)", norm)[0].strip()
    norm = norm.replace("?", "").strip()
    words = [w for w in norm.split() if w not in STOP_WORDS and len(w) > 1]
    return " ".join(words) if words else norm


def get_root(word: str) -> str:
    if len(word) <= 3 or word in IRREGULARS:
        return IRREGULARS.get(word, word)
    for p in PREFIXES:
        if word.startswith(p) and len(word) - len(p) >= 3:
            word = word[len(p):]
            break
    for s in SUFFIXES:
        if word.endswith(s) and len(word) - len(s) >= 2:
            word = word[:-len(s)]
            break
    for irr, base in IRREGULARS.items():
        if len(irr) >= 3 and word.startswith(irr):
            return base
    return word


def tokenize_roots(text: str) -> set:
    clean = re.sub(r"[^α-ωa-z0-9\s]", " ", normalize(text))
    words = [w for w in clean.split() if w not in STOP_WORDS and len(w) > 1]
    if not words:
        words = [w for w in clean.split() if len(w) > 0]
    return {get_root(w) for w in words}


def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "ARES-1.0/1.0 (GPA Labs)"})
    with urllib.request.urlopen(req, timeout=5) as resp:
        return json.loads(resp.read().decode("utf-8"))


def trim_words(text: str, max_words: int) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]) + "..."


def search_wikipedia(query: str):
    for lang in ("el", "en"):
        try:
            search_url = (
                f"https://{lang}.wikipedia.org/w/api.php?action=query&list=search"
                f"&srsearch={urllib.parse.quote(query)}&srinfo=suggestion&utf8=&format=json&srlimit=3"
            )
            data = fetch_json(search_url).get("query", {})
            hits = data.get("search", [])
            sug = data.get("searchinfo", {}).get("suggestion")
            if not hits and sug:
                sug_url = (
                    f"https://{lang}.wikipedia.org/w/api.php?action=query&list=search"
                    f"&srsearch={urllib.parse.quote(sug)}&utf8=&format=json&srlimit=2"
                )
                hits = fetch_json(sug_url).get("query", {}).get("search", [])
            if hits:
                title = hits[0]["title"]
                summary_url = f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(title)}"
                summary_data = fetch_json(summary_url)
                extract = summary_data.get("extract", "").strip()
                if extract and "may refer to:" not in extract.lower():
                    return f"📚 [Wikipedia]: {extract}"
        except Exception:
            continue
    return None


def search_duckduckgo(query: str):
    try:
        ddg_url = f"https://api.duckduckgo.com/?q={urllib.parse.quote(query)}&format=json&no_html=1&skip_disambig=1"
        ddg = fetch_json(ddg_url)
        abstract = ddg.get("AbstractText", "").strip()
        if abstract:
            return f"🦆 [DuckDuckGo]: {abstract}"
        related = ddg.get("RelatedTopics", [])
        for item in related:
            if isinstance(item, dict) and item.get("Text"):
                return f"🦆 [DuckDuckGo]: {item['Text'].strip()}"
    except Exception:
        pass
    return None


def search_web(raw_msg: str):
    q = clean_search_query(raw_msg)
    if not q:
        return None
    wiki_res = search_wikipedia(q)
    if wiki_res:
        return wiki_res
    ddg_res = search_duckduckgo(q)
    if ddg_res:
        return ddg_res
    return None


def safe_eval_math(expr: str):
    expr = expr.replace("^", "**")
    if len(expr) > 60:
        raise ValueError("Expression too long")

    def _eval(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in SAFE_OPERATORS:
            left = _eval(node.left)
            right = _eval(node.right)
            if isinstance(node.op, ast.Pow):
                if abs(right) > 100 or abs(left) > 100000:
                    raise ValueError("Exponent or base too large")
            return SAFE_OPERATORS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in SAFE_OPERATORS:
            return SAFE_OPERATORS[type(node.op)](_eval(node.operand))
        raise ValueError("Invalid syntax")

    tree = ast.parse(expr, mode="eval").body
    result = _eval(tree)
    if isinstance(result, complex):
        raise ValueError("Complex result not supported")
    return round(result, 6) if isinstance(result, float) else result


class Ares1Standard:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.user_name = None
        self.notes = []
        self.memory = [(q, a, tokenize_roots(q)) for q, a in KNOWLEDGE_BASE]

    def show_stage(self, status_text: str):
        if not self.cfg.get("SHOW_STAGES", True):
            return
        sys.stdout.write(chr(13) + f"  [{status_text}]" + " " * 25)
        sys.stdout.flush()
        time.sleep(self.cfg.get("STAGE_DELAY", 0.22))

    def clear_stage(self):
        if not self.cfg.get("SHOW_STAGES", True):
            return
        sys.stdout.write(chr(13) + " " * 55 + chr(13))
        sys.stdout.flush()

    def finish_reply(self, text: str) -> str:
        self.clear_stage()
        return text

    def reply(self, raw_msg: str) -> str:
        self.show_stage("Thinking...")
        clean = normalize(raw_msg)
        if not clean:
            return self.finish_reply("Γράψε μου κάτι για να ξεκινήσουμε! ✍️")

        # 1. Αποθήκευση ονόματος χρήστη
        name_match = re.search(
            r"(?:με\s+λ[εέ]νε|ε[ιί]μαι\s+[οη]|ονομ[αά]ζομαι)\s+([Α-ΩΆΈΉΊΌΎΏα-ωάέήίόύώϊϋΐΰA-Za-z]+)",
            raw_msg.strip(),
            re.IGNORECASE
        )
        if name_match and normalize(name_match.group(1)) not in STOP_WORDS:
            self.show_stage("Processing...")
            self.user_name = name_match.group(1).capitalize()
            return self.finish_reply(f"Χάρηκα πολύ {self.user_name}! 🤝 Θα θυμάμαι το όνομά σου σε αυτή τη συνεδρία.")

        # 2. Σημειώσεις (Session Memory)
        if clean.startswith("σημειωσε:") or clean.startswith("σημειωσε "):
            self.show_stage("Creating...")
            sep = ":" if ":" in raw_msg else " "
            note_text = raw_msg.split(sep, 1)[1].strip()
            if note_text:
                self.notes.append(note_text)
                return self.finish_reply(f"📝 Αποθηκεύτηκε: «{note_text}»")
            return self.finish_reply("Γράψε κάτι μετά το «σημείωσε:».")

        if "δειξε σημειωσεισ" in clean or "οι σημειωσεισ" in clean or clean == "σημειωσεισ":
            self.show_stage("Working...")
            if not self.notes:
                return self.finish_reply("📋 Δεν έχεις αποθηκεύσει σημειώσεις ακόμα.")
            lines = ["📋 Οι σημειώσεις σου:"] + [f"  • {n}" for n in self.notes]
            return self.finish_reply(chr(10).join(lines))

        # 3. Εργαλεία (Κωδικός, Ζάρι, Νόμισμα, Ώρα)
        if "φτιαξε κωδικο" in clean or "password" in clean or "κωδικοσ" in clean:
            self.show_stage("Generating...")
            chars = string.ascii_letters + string.digits + "!@#$%"
            pwd = "".join(random.choices(chars, k=14))
            return self.finish_reply(f"🔐 Ισχυρός κωδικός: {pwd}")

        if "ζαρι" in clean:
            self.show_stage("Generating...")
            return self.finish_reply(f"🎲 Έφερα: {random.randint(1, 6)}!")

        if "κορωνα γραμματα" in clean or "νομισμα" in clean:
            self.show_stage("Generating...")
            return self.finish_reply(f"🪙 Έπεσε: {random.choice(['Κορώνα', 'Γράμματα'])}!")

        if "τι ωρα" in clean or "ημερομηνια" in clean or clean == "ωρα":
            self.show_stage("Working...")
            now = datetime.now()
            return self.finish_reply(f"🕒 {now.strftime('%d/%m/%Y — %H:%M')}")

        # 4. Ασφαλής Αριθμομηχανή
        math_cleaned = re.sub(r"(?:ποσο κανει|υπολογισε|λυσε|πραξη|=|\?)", "", clean).strip()
        if math_cleaned and re.fullmatch(r"[\d\s\+\-\*\/\%\^\(\)\.]+", math_cleaned):
            compact_math = math_cleaned.replace(" ", "")
            if any(ch.isdigit() for ch in compact_math) and any(op in compact_math for op in "+-*/%^"):
                self.show_stage("Working...")
                try:
                    res = safe_eval_math(compact_math)
                    return self.finish_reply(f"🧮 Αποτέλεσμα: {res}")
                except ZeroDivisionError:
                    return self.finish_reply("⚠️ Δεν επιτρέπεται η διαίρεση με το μηδέν.")
                except Exception:
                    return self.finish_reply("⚠️ Μη έγκυρη μαθηματική έκφραση.")

        # 5. Ανάλυση ερώτησης & Εύρεση στη βασική γνώση
        self.show_stage("Analyzing...")
        force_web = (
            "?" in raw_msg
            or any(clean.startswith(k) for k in (
                "ψαξε", "βρεσ", "τι ειναι", "ποιοσ ειναι", "ποια ειναι", "ποιο ειναι",
                "ποιοσ ηταν", "ποια ηταν", "πεσ μου", "πεσ για", "εξηγησε", "πωσ λειτουργει"
            ))
        )

        user_roots = tokenize_roots(clean)
        best_score = 0.0
        best_answer = None

        for _, ans, q_roots in self.memory:
            if not user_roots or not q_roots:
                continue
            intersection = len(user_roots & q_roots)
            union = len(user_roots | q_roots)
            jaccard = intersection / union
            overlap = intersection / min(len(user_roots), len(q_roots))
            score = (jaccard * 0.5) + (overlap * 0.5)

            if score > best_score:
                best_score = score
                best_answer = ans

        if best_answer and best_score >= self.cfg["MIN_CONFIDENCE"] and not force_web:
            self.show_stage("Processing...")
            if self.user_name and random.random() < 0.35:
                return self.finish_reply(f"{self.user_name}, {best_answer[0].lower() + best_answer[1:]}")
            return self.finish_reply(best_answer)

        # 6. Live Internet Search (Wikipedia + DuckDuckGo)
        if self.cfg["WEB_SEARCH"]:
            self.show_stage("Searching...")
            web_result = search_web(raw_msg)
            if web_result:
                self.show_stage("Generating...")
                return self.finish_reply(trim_words(web_result, self.cfg["MAX_WORDS"]))

        return self.finish_reply(
            "🤔 [ARES 1.0]: Δεν βρήκα αποτέλεσμα ούτε στη μνήμη ούτε στο Internet (Wikipedia & DuckDuckGo). "
            "Δοκίμασε με πιο απλές ή αγγλικές λέξεις!"
        )


def main():
    ai = Ares1Standard(CONFIG)
    print("=" * 60)
    print("  GPA LABS — ARES 1.0 (Standard Edition)")
    print("  Tiers: Planck | Flash Thought | Aqua | Standard")
    print("  Web: Wikipedia & DuckDuckGo Active | 0 External Files")
    print("=" * 60)

    while True:
        try:
            user_input = input(chr(10) + "Εσύ: ")
        except (EOFError, KeyboardInterrupt):
            print(chr(10) + "Έξοδος από το ARES 1.0.")
            break

        if normalize(user_input) in {"εξοδοσ", "exit", "quit"}:
            print("ARES 1.0: Τα λέμε σύντομα! 👋")
            break

        print("ARES 1.0:", ai.reply(user_input))


if __name__ == "__main__":
    main()
