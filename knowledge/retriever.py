#!/usr/bin/env python3
"""Tiny pure-Python BM25 retriever for LastSignal's curated offline facts.

No API, network, vector DB or additional dependencies. Treat retrieved text as
unreviewed source-linked context, NOT as validated medical/survival guidance.
"""
from __future__ import annotations
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re
import unicodedata


def tokenize(text: str) -> list[str]:
    text = unicodedata.normalize("NFKD", text).casefold().replace("đ", "d")
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", text)


def read_cards(path: Path) -> list[dict]:
    cards = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    ids = [card["id"] for card in cards]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate knowledge cards")
    return cards


class BM25Retriever:
    def __init__(self, cards: list[dict]):
        if not cards:
            raise ValueError("Knowledge pack is empty")
        self.cards = cards
        self.tokens = [tokenize(card["claim"]) for card in cards]
        self.freq = [Counter(words) for words in self.tokens]
        self.lengths = [len(x) for x in self.tokens]
        self.avglen = sum(self.lengths) / len(cards)
        self.df = Counter()
        for words in self.tokens:
            self.df.update(set(words))

    def search(self, query: str, limit: int = 3) -> list[dict]:
        terms = set(tokenize(query))
        scored = []
        N = len(self.cards)
        for i, freq in enumerate(self.freq):
            score = 0.0
            for term in terms:
                f = freq.get(term, 0)
                if not f:
                    continue
                df = self.df[term]
                idf = math.log(1 + (N-df+0.5)/(df+0.5))
                denominator = f + 1.5*(0.25 + 0.75*self.lengths[i]/max(self.avglen,1))
                score += idf * f*2.5 / denominator
            if score > 0:
                scored.append((score, self.cards[i]))
        scored.sort(key=lambda x: (-x[0], x[1]["id"]))
        return [{**card, "score": round(score, 4)} for score, card in scored[:max(0,limit)]]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("question", help="Vietnamese text query")
    parser.add_argument("--knowledge", default="knowledge/v1/facts.jsonl")
    parser.add_argument("--limit", type=int, default=3)
    args = parser.parse_args()
    found = BM25Retriever(read_cards(Path(args.knowledge))).search(args.question,args.limit)
    print(json.dumps({"query":args.question,"matches":found},ensure_ascii=False,indent=2))

if __name__ == "__main__":
    main()
