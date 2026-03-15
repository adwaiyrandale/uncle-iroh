import os
import re
from pathlib import Path


PHILOSOPHY_KEYWORDS = {
    "stoic": [
        "stoic", "stoicism", "marcus aurelius", "seneca", "epictetus",
        "meditations", "letters from a stoic", "enchiridion", "discourses",
        "virtue", "control", "accept", "fate", "amor fati", "rational"
    ],
    "taoist": [
        "tao", "taoist", "taoism", "laozi", "lao tzu", "zhuangzi", "liezi",
        "tao te ching", "wu wei", "effortless", "flow", "natural", "emptiness",
        "yin yang", "the way"
    ],
    "samurai": [
        "samurai", "bushido", "musashi", "miyamoto musashi", "hagakure",
        "book of five rings", "unfettered mind", "bushido: the soul of japan",
        "honor", "discipline", "death", "warrior", "sword", "strategy"
    ],
    "existential": [
        "existential", "existentialism", "nietzsche", "camus", "kierkegaard",
        "sartre", "heidegger", "the stranger", "myth of sisyphus",
        "thus spoke zarathustra", "fear and trembling", "gay science",
        "meaning", "freedom", "absurd", "authenticity"
    ],
    "jungian": [
        "jung", "jungian", "analytical psychology", "carl jung",
        "archetype", "collective unconscious", "shadow", "anima", "animus",
        "individuation", "man and his symbols", "memories dreams reflections",
        "modern man in search of a soul", "king warrior magician lover"
    ]
}


def classify_book(title: str, author: str = "") -> list[str]:
    """Classify a book into one or more philosophies based on title and author."""
    text = f"{title} {author}".lower()
    
    scores = {}
    for philosophy, keywords in PHILOSOPHY_KEYWORDS.items():
        score = 0
        for keyword in keywords:
            if keyword in text:
                score += 1
        if score > 0:
            scores[philosophy] = score
    
    if not scores:
        return ["stoic"]  # Default
    
    max_score = max(scores.values())
    return [p for p, s in scores.items() if s == max_score]


def auto_distribute_book(file_path: str, philosophies: list[str], knowledge_dir: str) -> dict:
    """Copy book to appropriate philosophy folders."""
    import shutil
    
    results = {}
    file_name = os.path.basename(file_path)
    
    for philosophy in philosophies:
        dest_dir = os.path.join(knowledge_dir, philosophy)
        os.makedirs(dest_dir, exist_ok=True)
        
        dest_path = os.path.join(dest_dir, file_name)
        if not os.path.exists(dest_path):
            shutil.copy2(file_path, dest_path)
            results[philosophy] = dest_path
        else:
            results[philosophy] = f"Already exists: {dest_path}"
    
    return results


def scan_knowledge_folder(knowledge_dir: str) -> dict:
    """Scan knowledge folder and return books by philosophy."""
    books_by_philosophy = {}
    
    for philosophy in PHILOSOPHY_KEYWORDS.keys():
        phil_dir = os.path.join(knowledge_dir, philosophy)
        if os.path.exists(phil_dir):
            files = [f for f in os.listdir(phil_dir) if f.endswith(('.txt', '.md'))]
            books_by_philosophy[philosophy] = files
    
    return books_by_philosophy
