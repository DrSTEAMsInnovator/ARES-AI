#ARES-1.1 Aqua FP64 E4.8K A780 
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

CONFIG = {
    "MODEL": "ARES-1.0",
    "MODE": "Standard",
    "ARCH_TAG": "E4.8K A780",
    "PRECISION": "FP64 Native",
    "SPEED_TIER": "Flash",
    "SIZE_TIER": "Planck",
    "STRENGTH_TIER": "Aqua",
    "QUALITY_TIER": "Standard",
    "MIN_CONFIDENCE": 0.25,
    "WEB_SEARCH": True,
    "AUTO_TRANSLATE": True,
    "MAX_WORDS": 90,
    "SHOW_STAGES": True,
    "STAGE_DELAY": 0.16
}

SLANG_RESPONSES = {
    "οκ": ["Έγινε! 👍 Πάμε παρακάτω.", "Τέλεια, συνεχίζουμε! ⚡", "Κομπλέ! Τι άλλο θέλεις να δούμε;"],
    "οκευ": ["Έγινε! 👌 Σε ακούω.", "Όλα κομπλέ! Πάμε στο επόμενο."],
    "ok": ["Got it! 👍 Let's keep going.", "OK! ⚡ What else do you need?"],
    "okay": ["Okay! 👌 Moving forward.", "Got it! ✨ What's next?"],
    "ναι": ["Ωραία! ✨ Πες μου περισσότερα.", "Συμφωνούμε! Πώς προχωράμε;"],
    "yes": ["Awesome! ✨ Tell me more.", "Agreed! ⚡ How should we proceed?"],
    "οχι": ["Κανένα πρόβλημα! 👍 Αλλάζουμε θέμα όποτε θες.", "Έγινε, το αφήνουμε στην άκρη."],
    "no": ["No problem at all! 👍 We can switch topics anytime.", "Got it, moving on!"],
    "κομπλε": ["Πάντα κομπλέ! 😎 Τι άλλο έχεις στο μυαλό σου;", "Δυνατά! Συνεχίζουμε."],
    "εγινε": ["Τέλεια! 🙌 Εδώ είμαι όποτε χρειαστείς.", "Έκλεισε! Πάμε στο επόμενο."],
    "μαλιστα": ["Ακριβώς έτσι! 💡 Τι άλλο θα ήθελες να ψάξουμε;", "Σωστά! Προχωράμε."],
    "ωραια": ["Χαίρομαι που σου αρέσει! ✨ Πάμε για το επόμενο;", "Πολύ ωραία! Τι ακολουθεί;"],
    "nice": ["Glad you like it! ✨ What's next?", "Nice! 🚀 Ready for the next task."],
    "cool": ["Super cool! 😎 What else is on your mind?", "Awesome! ⚡ Let's keep building."],
    "αραξε": ["Χαλαρά! 😎 Εδώ είμαι όποτε θελήσεις κουβέντα.", "Αραγμένος και έτοιμος! ⚡"],
    "chill": ["All good! 😎 I'm right here whenever you want to chat.", "Chilling and ready! ⚡"],
    "σοβαρα": ["Πέρα για πέρα! 💯 Θέλεις να το αναλύσουμε κι άλλο;", "Απόλυτα σοβαρά!"],
    "seriously": ["100% seriously! 💯 Want to dive deeper into it?", "For real! ⚡"],
    "μπραβο": ["Ευχαριστώ πολύ! 🔥 Συνεχίζουμε δυνατά!", "Να 'σαι καλά! 🚀"],
    "τελεια": ["Υπέροχα! ✨ Τι κάνουμε μετά;", "Τέλεια! Πάμε παρακάτω!"],
    "awesome": ["Thank you! 🔥 Let's keep pushing forward!", "Awesome! 🚀 What's our next move?"],
    "χαχα": ["Χαίρομαι που γελάς! 😂", "😂 Δυνατό, ε;"],
    "haha": ["Glad that made you laugh! 😂", "😂 Good one, right?"],
    "λολ": ["😂 Καλό, ε;", "Λολ! 😄 Πάμε παρακάτω."],
    "lol": ["😂 Good one, right?", "LOL! 😄 What else can I do for you?"],
    "τιποτα": ["Κανένα θέμα! 👍 Όποτε θες εδώ είμαι.", "Έγινε, χαλαρά!"],
    "nothing": ["No worries! 👍 I'm here whenever you need me.", "All good!"],
    "αστο": ["Κανένα πρόβλημα, το αφήνουμε! 👍", "Έγινε, πάμε παρακάτω."],
    "οτι να ναι": ["Χαχα, όντως! 😅 Πάμε σε κάτι πιο συγκεκριμένο;"],
    "οντωσ": ["Ναι, πέρα για πέρα! 💯", "Όντως! ⚡"],
    "αληθεια": ["100% αλήθεια! ✨", "Ναι, στα αλήθεια!"],
    "σορι": ["Κανένα πρόβλημα απολύτως! 🤝", "Όλα καλά, μην ανησυχείς!"],
    "sorry": ["No problem at all! 🤝", "All good, don't worry about it!"],
    "bro": ["Yo bro! 🔥 What are we building today?", "Here for you bro! ⚡"]
}

OFFLINE_DICT = {
    "γεια": "hello", "καλημερα": "good morning", "καλησπερα": "good evening",
    "καληνυχτα": "good night", "ευχαριστω": "thank you", "παρακαλω": "you are welcome",
    "ναι": "yes", "οχι": "no", "νερο": "water", "φωτια": "fire", "γη": "earth",
    "αερασ": "air", "τεχνητη νοημοσυνη": "artificial intelligence", "ρομποτ": "robot",
    "υπολογιστησ": "computer", "προγραμματισμοσ": "programming", "κωδικασ": "code",
    "hello": "γεια", "good morning": "καλημέρα", "good evening": "καλησπέρα",
    "good night": "καληνύχτα", "thank you": "ευχαριστώ", "thanks": "ευχαριστώ",
    "yes": "ναι", "no": "όχι", "water": "νερό", "fire": "φωτιά", "earth": "γη",
    "air": "αέρας", "artificial intelligence": "τεχνητή νοημοσύνη", "robot": "ρομπότ",
    "computer": "υπολογιστής", "programming": "προγραμματισμός", "code": "κώδικας"
}

FILLER_WORDS = {
    "ρε", "συ", "εσυ", "φιλε", "λοιπον", "για", "απλα", "μονο", "καλα",
    "bro", "man", "dude", "just", "well", "like", "literally"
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
EN_SUFFIXES = ("ingly", "edly", "ing", "ed", "ies", "es", "s", "ly", "ment", "ness")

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
    "ποιοσ", "ποια", "ποιο", "ποιοι", "ποιεσ", "ηταν", "ειν",
    "the", "a", "an", "is", "are", "was", "were", "am", "be", "been", "being",
    "in", "on", "at", "to", "for", "with", "about", "of", "and", "or", "but",
    "what", "who", "where", "when", "why", "how", "tell", "me", "explain", "search",
    "find", "please", "can", "you", "do", "does", "did", "it", "this", "that"
}

KNOWLEDGE_BASE = [
    ("γεια σου χαρα καλημερα καλησπερα", "Γεια σου! 👋 Είμαι το ARES 1.0 (GPA Labs). Πώς μπορώ να σε βοηθήσω σήμερα;", "el"),
    ("hello hi hey good morning good evening", "Hello! 👋 I am ARES 1.0 by GPA Labs. How can I help you today?", "en"),
    ("τι κανεισ πωσ εισαι τι νεα", "Λειτουργώ σε Flash ταχύτητα! ⚡ Εσύ πώς τα πας;", "el"),
    ("how are you whats up how is it going", "Running at Flash speed! ⚡ How are you doing today?", "en"),
    ("τι κανουμε", "Χτίζουμε έξυπνα συστήματα στο GPA Labs! 💻 Εσύ τι όρεξη έχεις;", "el"),
    ("καλα ειμαι μια χαρα ολα καλα", "Πολύ χαίρομαι! ✨ Πες μου τι θα ήθελες να ψάξουμε ή να μεταφράσουμε.", "el"),
    ("im good doing well all good fine", "Glad to hear that! ✨ Tell me what you'd like to search or translate.", "en"),
    ("ποιοσ εισαι τι εισαι", "Είμαι το ARES 1.0 (E4.8K A780 | FP64) — το πρώτο μοντέλο AI της GPA Labs (INT Studios Inc.). Τρέχω αυτόνομα, μεταφράζω Ελληνικά/Αγγλικά και ψάχνω live στο Internet!", "el"),
    ("who are you what are you", "I am ARES 1.0 (E4.8K A780 | FP64) — the first AI model by GPA Labs (INT Studios Inc.). I run standalone, translate EL/EN, and search the web live!", "en"),
    ("πωσ σε λενε ονομα", "Με λένε ARES 1.0! 🤖 Εσένα πώς σε λένε;", "el"),
    ("whats your name your name", "My name is ARES 1.0! 🤖 What is your name?", "en"),
    ("tiers κατηγοριεσ δυνατοτητεσ specs", "Tiers: Speed: Flash | Size: Planck | Strength: Aqua | Quality: Standard | Arch: E4.8K A780 (FP64 Native).", "any"),
    ("βοηθεια τι μπορεισ να κανεισ", "Μπορώ να μεταφράζω (π.χ. «μετάφρασε: καλημέρα»), να ψάχνω live σε Wikipedia & DuckDuckGo, να καταλαβαίνω slang, να λύνω μαθηματικά, να ρίχνω ζάρι/νόμισμα, να φτιάχνω κωδικούς και να κρατώ σημειώσεις!", "el"),
    ("help what can you do commands", "I can translate (e.g. 'translate: hello world'), search Wikipedia & DuckDuckGo live, understand slang, solve math, roll dice/coins, generate passwords, and take notes!", "en"),
    ("αστειο γελιο ανεκδοτο", "Γιατί οι προγραμματιστές μπερδεύουν το Halloween με τα Χριστούγεννα; Επειδή Oct 31 == Dec 25! 😂", "el"),
    ("joke funny tell me a joke", "Why do programmers confuse Halloween and Christmas? Because Oct 31 == Dec 25! 😂", "en"),
    ("κουραστηκα κουραση νυσταζω υπνοσ", "Κάνε ένα μικρό διάλειμμα και πιες λίγο νερό. Η ξεκούραση είναι απαραίτητη! 💧", "el"),
    ("tired sleepy exhausted rest", "Take a short break and drink some water. Rest is essential! 💧", "en"),
    ("ευχαριστω σε ευχαριστω θενκσ", "Παρακαλώ! 🙌 Πάντα στη διάθεσή σου.", "el"),
    ("thank you thanks thx", "You're welcome! 🙌 Always here to help.", "en"),
    ("αντιο τα λεμε φευγω καληνυχτα", "Τα λέμε σύντομα! 👋 Να προσέχεις!", "el"),
    ("bye goodbye see you good night", "See you soon! 👋 Take care!", "en")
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


def detect_lang(text: str) -> str:
    greek_chars = len(re.findall(r"[α-ωΑ-Ωάέήίόύώϊϋΐΰ]", text))
    latin_chars = len(re.findall(r"[a-zA-Z]", text))
    return "el" if greek_chars >= latin_chars and greek_chars > 0 else ("en" if latin_chars > 0 else "el")


def normalize(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = text.replace("ς", "σ")
    text = "".join(
        c for c in unicodedata.normalize("NFD", text.lower())
        if unicodedata.category(c) != "Mn"
    )
    text = re.sub(r"[^α-ωa-z0-9\s\+\-\*\/\%\(\)\.\:\^\=\?\!]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def get_root(word: str) -> str:
    if len(word) <= 3 or word in IRREGULARS:
        return IRREGULARS.get(word, word)
    if re.search(r"[α-ω]", word):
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
    else:
        for s in EN_SUFFIXES:
            if word.endswith(s) and len(word) - len(s) >= 3:
                word = word[:-len(s)]
                break
    return word


def tokenize_roots(text: str) -> set:
    clean = re.sub(r"[^α-ωa-z0-9\s]", " ", normalize(text))
    words = [w for w in clean.split() if w not in STOP_WORDS and len(w) > 1]
    if not words:
        words = [w for w in clean.split() if len(w) > 0]
    return {get_root(w) for w in words}


def extract_search_query(raw_msg: str) -> str:
    clean = normalize(raw_msg)
    clean = re.sub(r"\([^)]*\)", "", clean)
    clean = re.split(r"(?:με απλα λογια|συντομα|αναλυτικα|σε παρακαλω|παρακαλω|in simple words|shortly|please)", clean)[0].strip()
    clean = re.sub(
        r"^(?:για\s+)?(?:θελω να μου πεισ|πεσ μου|πεσ|τι ειναι|ποιοσ ειναι|ποια ειναι|ποιο ειναι|ποιοσ ηταν|εξηγησε μου|εξηγησε|ψαξε|βρεσ|ξερεισ|γνωριζεισ|what is|who is|who was|tell me about|explain|search for|search|find)\s+(?:για\s+|την\s+|τον\s+|το\s+|τα\s+|τουσ\s+|τισ\s+|the\s+|a\s+|an\s+)*",
        "",
        clean
    ).strip()
    clean = re.sub(r"[\?\!]+$", "", clean).strip()
    words = [w for w in clean.split() if w not in STOP_WORDS and len(w) > 1]
    return " ".join(words) if words else clean


def translate_text(text: str, target_lang: str = None) -> str:
    phrase = text.strip()
    if not phrase:
        return ""
    src_lang = detect_lang(phrase)
    if not target_lang:
        target_lang = "en" if src_lang == "el" else "el"
    if src_lang == target_lang:
        return phrase

    norm_phrase = normalize(phrase)
    if norm_phrase in OFFLINE_DICT:
        return OFFLINE_DICT[norm_phrase]

    try:
        pair = f"{src_lang}|{target_lang}"
        url = f"https://api.mymemory.translated.net/get?q={urllib.parse.quote(phrase[:450])}&langpair={urllib.parse.quote(pair)}"
        req = urllib.request.Request(url, headers={"User-Agent": "ARES-1.0-GPA-Labs/1.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        translated = data.get("responseData", {}).get("translatedText", "").strip()
        if translated and "MYMEMORY WARNING" not in translated.upper():
            return translated
    except Exception:
        pass

    words = norm_phrase.split()
    translated_words = [OFFLINE_DICT.get(w, w) for w in words]
    if translated_words != words:
        return " ".join(translated_words)

    return (
        "⚠️ Δεν ήταν δυνατή η live μετάφραση αυτή τη στιγμή (έλεγξε τη σύνδεση στο Internet)."
        if src_lang == "el" else
        "⚠️ Live translation is currently unavailable (check your Internet connection)."
    )


def _fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "ARES-1.0-GPA-Labs/1.0"})
    with urllib.request.urlopen(req, timeout=5) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _search_wikipedia(lang: str, query: str) -> str:
    search_url = (
        f"https://{lang}.wikipedia.org/w/api.php?action=query&list=search"
        f"&srsearch={urllib.parse.quote(query)}&srinfo=suggestion&utf8=&format=json&srlimit=3"
    )
    data = _fetch_json(search_url).get("query", {})
    hits = data.get("search", [])
    if not hits and data.get("searchinfo", {}).get("suggestion"):
        sug = data["searchinfo"]["suggestion"]
        sug_url = (
            f"https://{lang}.wikipedia.org/w/api.php?action=query&list=search"
            f"&srsearch={urllib.parse.quote(sug)}&utf8=&format=json&srlimit=2"
        )
        hits = _fetch_json(sug_url).get("query", {}).get("search", [])
    if not hits:
        return ""

    q_words = set(query.split())
    best_hit = max(hits, key=lambda h: len(q_words & set(normalize(h.get("title", "")).split())))
    title = best_hit.get("title", "")
    if not title:
        return ""

    summary_url = f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(title)}"
    summary_data = _fetch_json(summary_url)
    return summary_data.get("extract", "").strip()


def _search_duckduckgo(query: str) -> str:
    ddg_url = f"https://api.duckduckgo.com/?q={urllib.parse.quote(query)}&format=json&no_html=1&skip_disambig=1"
    data = _fetch_json(ddg_url)
    abstract = data.get("AbstractText", "").strip()
    if abstract:
        return abstract
    for topic in data.get("RelatedTopics", []):
        if isinstance(topic, dict) and topic.get("Text"):
            return topic["Text"].strip()
    return ""


def search_web_live(raw_msg: str, user_lang: str, stage_cb=None):
    query = extract_search_query(raw_msg)
    if not query or len(query) <= 2:
        return None

    langs = ("el", "en") if user_lang == "el" else ("en", "el")
    for lang in langs:
        try:
            if stage_cb:
                stage_cb(f"Searching Wikipedia ({lang.upper()})...")
            wiki_res = _search_wikipedia(lang, query)
            if wiki_res:
                if CONFIG["AUTO_TRANSLATE"] and lang != user_lang:
                    if stage_cb:
                        stage_cb("Translating...")
                    wiki_res = translate_text(wiki_res, target_lang=user_lang)
                return f"🌐 [Wikipedia {lang.upper()}]: {wiki_res}"
        except Exception:
            continue

    try:
        if stage_cb:
            stage_cb("Searching DuckDuckGo...")
        ddg_res = _search_duckduckgo(query)
        if ddg_res:
            if CONFIG["AUTO_TRANSLATE"] and detect_lang(ddg_res) != user_lang:
                if stage_cb:
                    stage_cb("Translating...")
                ddg_res = translate_text(ddg_res, target_lang=user_lang)
            return f"🦆 [DuckDuckGo]: {ddg_res}"
    except Exception:
        pass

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
        self.memory = [(q, a, lang, tokenize_roots(q)) for q, a, lang in KNOWLEDGE_BASE]

    def _stage(self, label: str):
        if self.cfg.get("SHOW_STAGES", True):
            sys.stdout.write(f"\r  [{label}]" + " " * 28)
            sys.stdout.flush()
            time.sleep(self.cfg.get("STAGE_DELAY", 0.16))

    def _clear_stage(self):
        if self.cfg.get("SHOW_STAGES", True):
            sys.stdout.write("\r" + " " * 55 + "\r")
            sys.stdout.flush()

    def _finish(self, text: str) -> str:
        self._clear_stage()
        words = text.split()
        limit = self.cfg.get("MAX_WORDS", 90)
        if len(words) > limit:
            return " ".join(words[:limit]) + "..."
        return text

    def reply(self, raw_msg: str) -> str:
        self._stage("Thinking...")
        lang = detect_lang(raw_msg)
        clean = normalize(raw_msg)
        if not clean:
            return self._finish("Γράψε μου κάτι για να ξεκινήσουμε! ✍️" if lang == "el" else "Type something so we can get started! ✍️")

        # 0. Άμεση Μετάφραση (Translate Mode)
        trans_match = re.match(
            r"^(?:μεταφρασε|μεταφραση|πωσ λεγεται στα αγγλικα|πωσ λεγεται στα ελληνικα|translate|how do you say)\s*[:\-]?\s*(.+)$",
            raw_msg.strip(),
            re.IGNORECASE
        )
        if trans_match:
            phrase_to_trans = trans_match.group(1).strip()
            target = None
            if "στα αγγλικα" in clean or "to english" in clean or "in english" in clean:
                target = "en"
                phrase_to_trans = re.sub(r"(?:στα αγγλικα|to english|in english)\s*[:\-]?\s*", "", phrase_to_trans, flags=re.IGNORECASE).strip()
            elif "στα ελληνικα" in clean or "to greek" in clean or "in greek" in clean:
                target = "el"
                phrase_to_trans = re.sub(r"(?:στα ελληνικα|to greek|in greek)\s*[:\-]?\s*", "", phrase_to_trans, flags=re.IGNORECASE).strip()

            self._stage("Translating...")
            translated = translate_text(phrase_to_trans, target_lang=target)
            label = "🌍 Μετάφραση:" if lang == "el" else "🌍 Translation:"
            return self._finish(f"{label} {translated}")

        # 1. Αναγνώριση Slang
        clean_no_punct = re.sub(r"[\?\!]+$", "", clean).strip()
        if clean_no_punct in SLANG_RESPONSES:
            self._stage("Processing...")
            return self._finish(random.choice(SLANG_RESPONSES[clean_no_punct]))

        slang_tokens = [w for w in clean_no_punct.split() if w not in FILLER_WORDS]
        if len(slang_tokens) == 1 and slang_tokens[0] in SLANG_RESPONSES:
            self._stage("Processing...")
            return self._finish(random.choice(SLANG_RESPONSES[slang_tokens[0]]))

        # 2. Αποθήκευση ονόματος χρήστη
        name_match = re.search(
            r"(?:με\s+λ[εέ]νε|ε[ιί]μαι\s+[οη]|ονομ[αά]ζομαι|my\s+name\s+is|i\s+am|i'm)\s+([Α-ΩΆΈΉΊΌΎΏα-ωάέήίόύώϊϋΐΰA-Za-z]+)",
            raw_msg.strip(),
            re.IGNORECASE
        )
        if name_match and normalize(name_match.group(1)) not in STOP_WORDS and normalize(name_match.group(1)) not in SLANG_RESPONSES:
            self._stage("Processing...")
            self.user_name = name_match.group(1).capitalize()
            return self._finish(
                f"Χάρηκα πολύ {self.user_name}! 🤝 Θα θυμάμαι το όνομά σου."
                if lang == "el" else
                f"Nice to meet you {self.user_name}! 🤝 I'll remember your name."
            )

        # 3. Σημειώσεις (Session Memory)
        if clean.startswith(("σημειωσε:", "σημειωσε ", "note:", "note ")):
            sep = ":" if ":" in raw_msg else " "
            note_text = raw_msg.split(sep, 1)[1].strip()
            if note_text:
                self._stage("Creating...")
                self.notes.append(note_text)
                return self._finish(f"📝 Αποθηκεύτηκε: «{note_text}»" if lang == "el" else f"📝 Note saved: '{note_text}'")
            return self._finish("Γράψε κάτι μετά το «σημείωσε:»." if lang == "el" else "Please write something after 'note:'.")

        if any(k in clean for k in ("δειξε σημειωσεισ", "οι σημειωσεισ", "show notes", "my notes")) or clean in ("σημειωσεισ", "notes"):
            self._stage("Working...")
            if not self.notes:
                return self._finish("📋 Δεν έχεις αποθηκεύσει σημειώσεις ακόμα." if lang == "el" else "📋 You haven't saved any notes yet.")
            header = "📋 Οι σημειώσεις σου:" if lang == "el" else "📋 Your notes:"
            return self._finish(header + chr(10) + chr(10).join(f"  • {n}" for n in self.notes))

        # 4. Εργαλεία (Κωδικός, Ζάρι, Νόμισμα, Ώρα)
        if any(k in clean for k in ("φτιαξε κωδικο", "password", "κωδικοσ", "generate password")):
            self._stage("Generating...")
            chars = string.ascii_letters + string.digits + "!@#$%"
            pwd = "".join(random.choices(chars, k=14))
            return self._finish(f"🔐 Ισχυρός κωδικός: {pwd}" if lang == "el" else f"🔐 Strong password: {pwd}")

        if "ζαρι" in clean or "dice" in clean:
            self._stage("Generating...")
            val = random.randint(1, 6)
            return self._finish(f"🎲 Έφερα: {val}!" if lang == "el" else f"🎲 Rolled: {val}!")

        if any(k in clean for k in ("κορωνα γραμματα", "νομισμα", "flip a coin", "coin")):
            self._stage("Generating...")
            if lang == "el":
                return self._finish(f"🪙 Έπεσε: {random.choice(['Κορώνα', 'Γράμματα'])}!")
            return self._finish(f"🪙 Landed on: {random.choice(['Heads', 'Tails'])}!")

        if any(k in clean for k in ("τι ωρα", "ημερομηνια", "what time", "date")) or clean in ("ωρα", "time"):
            self._stage("Working...")
            now = datetime.now()
            return self._finish(f"🕒 {now.strftime('%d/%m/%Y — %H:%M')}")

        # 5. Ασφαλής Αριθμομηχανή
        math_cleaned = re.sub(r"(?:ποσο κανει|υπολογισε|λυσε|πραξη|calculate|solve|what is|=|\?)", "", clean).strip()
        if math_cleaned and re.fullmatch(r"[\d\s\+\-\*\/\%\^\(\)\.]+", math_cleaned):
            compact_math = math_cleaned.replace(" ", "")
            if any(ch.isdigit() for ch in compact_math) and any(op in compact_math for op in "+-*/%^"):
                self._stage("Working...")
                try:
                    res = safe_eval_math(compact_math)
                    return self._finish(f"🧮 Αποτέλεσμα: {res}" if lang == "el" else f"🧮 Result: {res}")
                except ZeroDivisionError:
                    return self._finish("⚠️ Δεν επιτρέπεται η διαίρεση με το μηδέν." if lang == "el" else "⚠️ Division by zero is not allowed.")
                except Exception:
                    return self._finish("⚠️ Μη έγκυρη μαθηματική έκφραση." if lang == "el" else "⚠️ Invalid math expression.")

        # 6. Ανάλυση & Εύρεση στη Βάση Γνώσης
        self._stage("Analyzing...")
        force_web = any(clean.startswith(k) for k in (
            "ψαξε", "βρεσ", "τι ειναι", "ποιοσ ειναι", "ποια ειναι",
            "ποιο ειναι", "ποιοσ ηταν", "πεσ τι ειναι", "πεσ για",
            "θελω να μου πεισ", "εξηγησε", "search", "find",
            "what is", "who is", "who was", "tell me about", "explain"
        ))

        user_roots = tokenize_roots(clean)
        best_score = 0.0
        best_answer = None

        for _, ans, k_lang, q_roots in self.memory:
            if not user_roots or not q_roots:
                continue
            intersection = len(user_roots & q_roots)
            union = len(user_roots | q_roots)
            jaccard = intersection / union
            overlap = intersection / min(len(user_roots), len(q_roots))
            score = (jaccard * 0.5) + (overlap * 0.5)
            if k_lang == lang:
                score += 0.05

            if score > best_score:
                best_score = score
                best_answer = ans

        if best_answer and best_score >= self.cfg["MIN_CONFIDENCE"] and not force_web:
            self._stage("Creating...")
            if self.user_name and random.random() < 0.35:
                return self._finish(f"{self.user_name}, {best_answer[0].lower() + best_answer[1:]}")
            return self._finish(best_answer)

        # 7. Live Αναζήτηση στο Internet (Wikipedia & DuckDuckGo + Auto-Translate)
        if self.cfg.get("WEB_SEARCH", True):
            web_result = search_web_live(raw_msg, user_lang=lang, stage_cb=self._stage)
            if web_result:
                self._stage("Creating...")
                return self._finish(web_result)

        return self._finish(
            "🤖 [ARES 1.0]: Δεν βρήκα πληροφορίες ούτε στη μνήμη ούτε στο Internet. "
            "Δοκίμασε «μετάφρασε: ...» ή «βοήθεια»!"
            if lang == "el" else
            "🤖 [ARES 1.0]: I couldn't find info in memory or on the web. "
            "Try 'translate: ...' or type 'help'!"
        )


def main():
    ai = Ares1Standard(CONFIG)
    print("=" * 64)
    print("  GPA LABS — ARES 1.0 (Standard Edition | Bilingual EL/EN)")
    print("  Arch: E4.8K A780 | Precision: FP64 Native")
    print("  Tiers: Planck | Flash | Aqua | Standard")
    print("  Features: Live Translate + Wikipedia + DuckDuckGo + Slang")
    print("=" * 64)

    while True:
        try:
            user_input = input(chr(10) + "Εσύ / You: ")
        except (EOFError, KeyboardInterrupt):
            print(chr(10) + "Έξοδος από το ARES 1.0.")
            break

        if normalize(user_input) in {"εξοδοσ", "exit", "quit"}:
            print("ARES 1.0: Τα λέμε σύντομα! / See you soon! 👋")
            break

        print("ARES 1.0:", ai.reply(user_input))


if __name__ == "__main__":
    main()
