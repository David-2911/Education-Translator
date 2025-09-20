#!/usr/bin/env python3
"""
Nigerian TTS Dictionary Management Tool
---------------------------------------
This script helps manage pronunciation dictionaries and phrase collections
for Nigerian languages used by the TTS system.

Usage:
    python manage_dictionaries.py add-word yoruba "hello" "bawo"
    python manage_dictionaries.py add-phrase igbo "Welcome to class" "Nnọọ na klaasị"
    python manage_dictionaries.py list yoruba
"""

import os
import sys
import json
from pathlib import Path

# Base directory for language resources
RESOURCES_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources"
)

# Supported languages
SUPPORTED_LANGUAGES = ["yoruba", "hausa", "igbo"]


def ensure_directory():
    """Ensure resources directory exists"""
    os.makedirs(RESOURCES_DIR, exist_ok=True)


def get_pronunciation_dict_path(language):
    """Get path to pronunciation dictionary for a language"""
    return os.path.join(RESOURCES_DIR, f"{language}_pronunciation.json")


def get_phrases_dict_path(language):
    """Get path to phrases dictionary for a language"""
    return os.path.join(RESOURCES_DIR, f"{language}_phrases.json")


def load_dictionary(path):
    """Load a dictionary from a JSON file"""
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            print(f"Error: {path} contains invalid JSON.")
            return {}
    return {}


def save_dictionary(path, dictionary):
    """Save a dictionary to a JSON file"""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dictionary, f, ensure_ascii=False, indent=4)


def add_pronunciation(language, word, pronunciation):
    """Add a word and its pronunciation to the dictionary"""
    if language not in SUPPORTED_LANGUAGES:
        print(f"Unsupported language: {language}")
        print(f"Supported languages: {', '.join(SUPPORTED_LANGUAGES)}")
        return False

    dict_path = get_pronunciation_dict_path(language)
    dictionary = load_dictionary(dict_path)

    dictionary[word] = pronunciation
    save_dictionary(dict_path, dictionary)

    print(
        f"Added to {language} pronunciation dictionary: '{word}' -> '{pronunciation}'"
    )
    return True


def add_phrase(language, phrase, translation):
    """Add a phrase and its translation to the phrases dictionary"""
    if language not in SUPPORTED_LANGUAGES:
        print(f"Unsupported language: {language}")
        print(f"Supported languages: {', '.join(SUPPORTED_LANGUAGES)}")
        return False

    phrases_path = get_phrases_dict_path(language)
    phrases = load_dictionary(phrases_path)

    phrases[phrase] = translation
    save_dictionary(phrases_path, phrases)

    print(f"Added to {language} phrases: '{phrase}' -> '{translation}'")
    return True


def list_dictionary(language, dict_type="pronunciation"):
    """List all entries in a dictionary"""
    if language not in SUPPORTED_LANGUAGES:
        print(f"Unsupported language: {language}")
        print(f"Supported languages: {', '.join(SUPPORTED_LANGUAGES)}")
        return False

    if dict_type == "pronunciation":
        dict_path = get_pronunciation_dict_path(language)
        dict_name = "Pronunciation Dictionary"
    elif dict_type == "phrases":
        dict_path = get_phrases_dict_path(language)
        dict_name = "Phrases Dictionary"
    else:
        print(f"Unknown dictionary type: {dict_type}")
        return False

    dictionary = load_dictionary(dict_path)

    print(f"\n{language.capitalize()} {dict_name}:")
    print("-" * 50)

    if not dictionary:
        print("Dictionary is empty.")
    else:
        max_key_length = max(len(key) for key in dictionary.keys())
        format_str = f"{{key:<{max_key_length + 2}}} -> {{value}}"

        for key, value in sorted(dictionary.items()):
            print(format_str.format(key=key, value=value))

    print("-" * 50)
    print(f"Total entries: {len(dictionary)}")
    return True


def print_usage():
    """Print usage information"""
    print("Nigerian TTS Dictionary Management Tool")
    print("--------------------------------------")
    print("Usage:")
    print("  python manage_dictionaries.py add-word <language> <word> <pronunciation>")
    print(
        "  python manage_dictionaries.py add-phrase <language> <phrase> <translation>"
    )
    print("  python manage_dictionaries.py list-words <language>")
    print("  python manage_dictionaries.py list-phrases <language>")
    print("\nSupported languages:")
    for lang in SUPPORTED_LANGUAGES:
        print(f"  - {lang}")


def main():
    """Main function"""
    ensure_directory()

    if len(sys.argv) < 2:
        print_usage()
        return

    command = sys.argv[1].lower()

    if command == "add-word" and len(sys.argv) == 5:
        language = sys.argv[2].lower()
        word = sys.argv[3]
        pronunciation = sys.argv[4]
        add_pronunciation(language, word, pronunciation)

    elif command == "add-phrase" and len(sys.argv) == 5:
        language = sys.argv[2].lower()
        phrase = sys.argv[3]
        translation = sys.argv[4]
        add_phrase(language, phrase, translation)

    elif command == "list-words" and len(sys.argv) == 3:
        language = sys.argv[2].lower()
        list_dictionary(language, "pronunciation")

    elif command == "list-phrases" and len(sys.argv) == 3:
        language = sys.argv[2].lower()
        list_dictionary(language, "phrases")

    else:
        print_usage()


if __name__ == "__main__":
    main()
