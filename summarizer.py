
# =========================================
# BRIEFLY AI - TEXT SUMMARIZATION ENGINE
# =========================================

import re
from collections import Counter


def summarize_text(text, summary_length="medium"):

    # Check input
    if not text or not text.strip():
        return "Please enter some text to summarize."

    # Split text into sentences
    sentences = re.split(
        r'(?<=[.!?])\s+',
        text.strip()
    )

    sentences = [
        sentence.strip()
        for sentence in sentences
        if len(sentence.strip().split()) >= 3
    ]

    if not sentences:
        return "Not enough text to generate a summary."

    if len(sentences) <= 2:
        return " ".join(sentences)

    # Basic English stop words
    stop_words = {
        "the", "is", "are", "was", "were", "a", "an",
        "and", "or", "but", "in", "on", "at", "to",
        "of", "for", "with", "by", "from", "as", "it",
        "this", "that", "these", "those", "be", "been",
        "being", "has", "have", "had", "do", "does",
        "did", "will", "would", "can", "could", "should",
        "may", "might", "must", "their", "they", "them",
        "he", "she", "his", "her", "we", "our", "you",
        "your", "i", "me", "my", "its", "who", "which"
    }

    # Calculate word frequencies
    words = re.findall(
        r'\b[a-zA-Z]+\b',
        text.lower()
    )

    useful_words = [
        word for word in words
        if word not in stop_words
    ]

    frequencies = Counter(useful_words)

    if not frequencies:
        return "Unable to identify important keywords."

    # Normalize frequencies
    max_frequency = max(frequencies.values())

    for word in frequencies:
        frequencies[word] /= max_frequency

    # Score every sentence
    sentence_scores = {}

    for index, sentence in enumerate(sentences):

        sentence_words = re.findall(
            r'\b[a-zA-Z]+\b',
            sentence.lower()
        )

        score = sum(
            frequencies.get(word, 0)
            for word in sentence_words
            if word not in stop_words
        )

        if sentence_words:
            score /= len(sentence_words)

        sentence_scores[index] = score

    # Select summary length
    total_sentences = len(sentences)

    if summary_length == "short":
        count = max(1, round(total_sentences * 0.25))

    elif summary_length == "detailed":
        count = max(1, round(total_sentences * 0.65))

    else:
        count = max(1, round(total_sentences * 0.40))

    count = min(count, total_sentences)

    # Select the most important sentences
    important_sentences = sorted(
        sentence_scores,
        key=sentence_scores.get,
        reverse=True
    )[:count]

    # Maintain original sentence order
    important_sentences.sort()

    summary = " ".join(
        sentences[index]
        for index in important_sentences
    )

    return summary
