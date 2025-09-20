"""
Nigerian TTS Enhancement Module
This module provides pronunciation rules and phonemic mappings for Nigerian languages
to improve text-to-speech quality.

Supported languages:
- Yoruba
- Hausa
- Igbo
"""

import re
import os
import json
from pathlib import Path

# Base directory for language resources
RESOURCES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "resources")

# Ensure resources directory exists
os.makedirs(RESOURCES_DIR, exist_ok=True)


class NigerianTTSEnhancer:
    """Class to enhance TTS for Nigerian languages"""

    def __init__(self, language):
        """Initialize the enhancer for a specific language

        Args:
            language (str): One of 'yoruba', 'hausa', 'igbo'
        """
        self.language = language.lower()
        self.pronunciation_dict = self._load_pronunciation_dict()
        self.syllable_rules = self._load_syllable_rules()
        self.common_phrases = self._load_common_phrases()

    def _load_pronunciation_dict(self):
        """Load pronunciation dictionary for the language"""
        # Default pronunciation dictionaries
        default_dicts = {
            "yoruba": {
                "ẹ": "eh",
                "ọ": "oh",
                "ṣ": "sh",
                "Ọ": "Oh",
                "Ẹ": "Eh",
                "Ṣ": "Sh",
                "à": "a",
                "á": "a",
                "è": "e",
                "é": "e",
                "ì": "i",
                "í": "i",
                "ò": "o",
                "ó": "o",
                "ù": "u",
                "ú": "u",
                "ǹ": "n",
                "ń": "n",
            },
            "igbo": {
                "ị": "i",
                "ụ": "u",
                "ọ": "o",
                "Ị": "I",
                "Ụ": "U",
                "Ọ": "O",
                "à": "a",
                "á": "a",
                "è": "e",
                "é": "e",
                "ì": "i",
                "í": "i",
                "ò": "o",
                "ó": "o",
                "ù": "u",
                "ú": "u",
                "ǹ": "n",
                "ń": "n",
            },
            "hausa": {
                "ƙ": "k",
                "ɗ": "d",
                "Ƙ": "K",
                "Ɗ": "D",
                "à": "a",
                "á": "a",
                "è": "e",
                "é": "e",
                "ì": "i",
                "í": "i",
            },
        }

        # Path to custom pronunciation dictionary if it exists
        dict_path = os.path.join(RESOURCES_DIR, f"{self.language}_pronunciation.json")

        # Try to load custom dictionary, otherwise use default
        try:
            if os.path.exists(dict_path):
                with open(dict_path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass

        return default_dicts.get(self.language, {})

    def _load_syllable_rules(self):
        """Load syllable stress rules for the language"""
        default_rules = {
            "yoruba": [
                # Yoruba syllable patterns
                (r"([aeiouAEIOU][ńǹ])", r"\1"),  # Nasal vowels
                (r"([aeiouAEIOU])", r"\1"),  # Simple vowels
            ],
            "igbo": [
                # Igbo syllable patterns
                (r"([aeiouAEIOU][ńǹ])", r"\1"),  # Nasal vowels
                (
                    r"(ch|gb|gh|gw|kp|kw|nw|ny|sh)([aeiouAEIOU])",
                    r"\1\2",
                ),  # Digraphs with vowels
            ],
            "hausa": [
                # Hausa syllable patterns
                (r"([aeiouAEIOU][ńǹ])", r"\1"),  # Nasal vowels
                (
                    r"(ts|ky|fy|ƙy|ƙw|gy|kw|gw)([aeiouAEIOU])",
                    r"\1\2",
                ),  # Digraphs with vowels
            ],
        }

        # Path to custom syllable rules if it exists
        rules_path = os.path.join(RESOURCES_DIR, f"{self.language}_syllables.json")

        # Try to load custom rules, otherwise use default
        try:
            if os.path.exists(rules_path):
                with open(rules_path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass

        return default_rules.get(self.language, [])

    def _load_common_phrases(self):
        """Load common phrases for the language"""
        # Path to common phrases file if it exists
        phrases_path = os.path.join(RESOURCES_DIR, f"{self.language}_phrases.json")

        # Try to load phrases dictionary, otherwise return empty dict
        try:
            if os.path.exists(phrases_path):
                with open(phrases_path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass

        return {}

    def apply_pronunciation_rules(self, text):
        """Apply pronunciation rules to improve TTS for the language

        Args:
            text (str): The text to enhance

        Returns:
            str: The enhanced text for better TTS pronunciation
        """
        # Apply character-by-character pronunciation rules
        for char, replacement in self.pronunciation_dict.items():
            text = text.replace(char, replacement)

        # Apply syllable rules
        for pattern, replacement in self.syllable_rules:
            text = re.sub(pattern, replacement, text)

        # Apply common phrase replacements for better pronunciation
        for phrase, pronunciation in self.common_phrases.items():
            text = text.replace(phrase, pronunciation)

        return text

    def enhance_numbers(self, text):
        """Convert numbers to words appropriate for the language

        Args:
            text (str): Text containing numbers

        Returns:
            str: Text with numbers converted to words
        """
        try:
            from num2words import num2words

            # Find all numbers in the text
            numbers = re.findall(r"\d+", text)

            # Map our language codes to num2words language codes
            num2words_lang_map = {
                "yoruba": "en",  # Fallback to English as Yoruba not supported
                "hausa": "en",  # Fallback to English as Hausa not supported
                "igbo": "en",  # Fallback to English as Igbo not supported
                "english": "en",
            }
            n2w_lang = num2words_lang_map.get(self.language, "en")

            # Replace each number with its word equivalent
            for num in numbers:
                try:
                    # Convert the number to words
                    num_as_words = num2words(int(num), lang=n2w_lang)

                    # Apply language-specific adjustments to the number words
                    if self.language == "yoruba":
                        # Yoruba number pronunciation adjustments
                        num_as_words = num_as_words.replace("hundred", "ọgọrun")
                        num_as_words = num_as_words.replace("thousand", "ẹgbẹrun")
                    elif self.language == "igbo":
                        # Igbo number pronunciation adjustments
                        num_as_words = num_as_words.replace("hundred", "narị")
                        num_as_words = num_as_words.replace("thousand", "puku")
                    elif self.language == "hausa":
                        # Hausa number pronunciation adjustments
                        num_as_words = num_as_words.replace("hundred", "dari")
                        num_as_words = num_as_words.replace("thousand", "dubu")

                    # Replace the number with its word equivalent
                    text = text.replace(num, num_as_words)
                except:
                    # If conversion fails, keep the original number
                    pass

            return text
        except ImportError:
            # If num2words is not available, return original text
            return text

    def enhance_text(self, text):
        """Apply all enhancement rules to the text

        Args:
            text (str): Original text

        Returns:
            str: Enhanced text for better TTS
        """
        # Convert numbers to words
        text = self.enhance_numbers(text)

        # Apply pronunciation rules
        text = self.apply_pronunciation_rules(text)

        return text

    @classmethod
    def create_pronunciation_dict(cls, language, custom_dict=None):
        """Create or update a pronunciation dictionary for a language

        Args:
            language (str): The language to create dictionary for
            custom_dict (dict, optional): Custom pronunciations to add/update
        """
        # Create enhancer to get default dictionary
        enhancer = cls(language)

        # Merge with custom dictionary if provided
        if custom_dict:
            enhancer.pronunciation_dict.update(custom_dict)

        # Save the dictionary
        dict_path = os.path.join(RESOURCES_DIR, f"{language}_pronunciation.json")
        with open(dict_path, "w", encoding="utf-8") as f:
            json.dump(enhancer.pronunciation_dict, f, ensure_ascii=False, indent=4)

        return enhancer.pronunciation_dict


# Example usage
if __name__ == "__main__":
    # Test the enhancer
    yoruba_enhancer = NigerianTTSEnhancer("yoruba")
    text = "Ẹ kú àárọ. Mo ní ọgọ́ta naira 50."
    enhanced = yoruba_enhancer.enhance_text(text)
    print(f"Original: {text}")
    print(f"Enhanced: {enhanced}")
