"""
Cryptographically secure password and passphrase generator.

Uses the Python 'secrets' module to generate high-entropy passwords
and XKCD-style passphrases under strict security constraints.
"""

import secrets
from typing import Dict, List, Set, Any
from utils import LOWERCASE, UPPERCASE, NUMBERS, SYMBOLS, XKCD_WORDS, logger


class PasswordGenerator:
    """Generates secure passwords and passphrases based on configuration settings."""

    def __init__(self) -> None:
        self.sr = secrets.SystemRandom()

    def generate_password(
        self,
        length: int,
        include_uppercase: bool,
        include_lowercase: bool,
        include_numbers: bool,
        include_symbols: bool,
        custom_symbols: str = SYMBOLS,
        exclude_ambiguous: bool = True,
        exclude_chars: str = "",
        prevent_repeats: bool = False,
        prevent_sequences: bool = True,
        require_all_groups: bool = True,
    ) -> str:
        """
        Generates a secure password under specified constraints.
        Returns:
            str: The generated password.
        Raises:
            ValueError: If constraints are impossible or no character sets are selected.
        """
        if length < 4 or length > 128:
            raise ValueError("Password length must be between 4 and 128 characters.")

        # 1. Define base pools
        pools: Dict[str, str] = {}
        if include_lowercase:
            pools["lowercase"] = LOWERCASE
        if include_uppercase:
            pools["uppercase"] = UPPERCASE
        if include_numbers:
            pools["numbers"] = NUMBERS
        if include_symbols:
            pools["symbols"] = custom_symbols if custom_symbols else SYMBOLS

        if not pools:
            raise ValueError("At least one character set must be selected.")

        # 2. Filter pools based on exclusions
        filtered_pools: Dict[str, str] = {}
        ambiguous_set = {"O", "0", "I", "l", "1"}
        exclude_set = set(exclude_chars)

        for cat, pool in pools.items():
            chars = list(pool)
            if exclude_ambiguous:
                chars = [c for c in chars if c not in ambiguous_set]
            if exclude_set:
                chars = [c for c in chars if c not in exclude_set]

            filtered_pool = "".join(chars)
            if not filtered_pool:
                raise ValueError(
                    f"The character set '{cat}' is empty after applying exclusion rules."
                )
            filtered_pools[cat] = filtered_pool

        # 3. Handle length checks for group requirement
        num_categories = len(filtered_pools)
        if require_all_groups and length < num_categories:
            raise ValueError(
                f"Password length ({length}) is too short to include at least "
                f"one character from each of the {num_categories} selected categories."
            )

        # 4. Generate the pool assignment sequence for each index
        pool_keys = list(filtered_pools.keys())
        pool_sequence: List[str] = []

        if require_all_groups:
            # Guarantee one of each category
            pool_sequence.extend(pool_keys)
            # Fill the rest randomly
            remaining = length - num_categories
            pool_sequence.extend(self.sr.choice(pool_keys) for _ in range(remaining))
            # Cryptographically secure shuffle of the pool sequence
            self.sr.shuffle(pool_sequence)
        else:
            pool_sequence = [self.sr.choice(pool_keys) for _ in range(length)]

        # 5. Populate character-by-character while respecting constraints
        password_chars: List[str] = []

        for idx, cat in enumerate(pool_sequence):
            pool = filtered_pools[cat]
            char = ""
            success = False

            # Attempt to choose a character satisfying constraints
            for _ in range(100):
                candidate = self.sr.choice(pool)

                # Check repeat constraint
                if prevent_repeats and password_chars and candidate == password_chars[-1]:
                    continue

                # Check sequence constraint (sequences like 'abc' or '123' or '321')
                if prevent_sequences and len(password_chars) >= 2:
                    c1 = password_chars[-2]
                    c2 = password_chars[-1]
                    if c1.isalnum() and c2.isalnum() and candidate.isalnum():
                        o1, o2, o3 = ord(c1), ord(c2), ord(candidate)
                        # Ascending: e.g. 1-2-3 or a-b-c
                        if o2 == o1 + 1 and o3 == o2 + 1:
                            continue
                        # Descending: e.g. 3-2-1 or c-b-a
                        if o2 == o1 - 1 and o3 == o2 - 1:
                            continue

                char = candidate
                success = True
                break

            if not success:
                # If constrained choices fail to find a match (e.g. pool is too small),
                # fallback to picking any character in the pool to prevent deadlock.
                char = self.sr.choice(pool)
                logger.debug(f"Constraints relaxed at position {idx} due to limited entropy pool.")

            password_chars.append(char)

        password = "".join(password_chars)
        logger.debug("Password generated successfully.")
        return password

    def generate_passphrase(
        self,
        num_words: int,
        include_numbers: bool,
        include_symbols: bool,
        separator: str = "-",
        word_list: List[str] = XKCD_WORDS,
    ) -> str:
        """
        Generates an XKCD-style passphrase.
        """
        if num_words < 3 or num_words > 10:
            raise ValueError("Passphrase must consist of 3 to 10 words.")
        if not word_list:
            raise ValueError("Word list cannot be empty.")

        # Pick random unique words where possible
        selected_words = []
        words_pool = list(word_list)

        for _ in range(num_words):
            if words_pool:
                word = self.sr.choice(words_pool)
                words_pool.remove(word)
            else:
                # Fallback to duplicates if pool runs dry
                word = self.sr.choice(word_list)
            selected_words.append(word)

        # Append a cryptographically secure random number to one word if requested
        if include_numbers:
            target_idx = self.sr.randint(0, num_words - 1)
            rand_num = self.sr.randint(10, 99)  # 2-digit number for entropy boost
            selected_words[target_idx] = f"{selected_words[target_idx]}{rand_num}"

        # Append a cryptographically secure random symbol to a word if requested
        if include_symbols:
            # Prefer a different word from the number if possible
            target_idx = self.sr.randint(0, num_words - 1)
            if include_numbers and num_words > 1:
                while selected_words[target_idx][-1].isdigit():
                    target_idx = self.sr.randint(0, num_words - 1)
            rand_sym = self.sr.choice(list("!@#$%^&*"))
            selected_words[target_idx] = f"{selected_words[target_idx]}{rand_sym}"

        passphrase = separator.join(selected_words)
        logger.debug(f"Passphrase generated successfully (words: {num_words}).")
        return passphrase
