# ShieldPass: Advanced Password Generator Studio

ShieldPass is a production-ready, cybersecurity-grade desktop application built in Python using PyQt6. It leverages cryptographically secure random number generation (`secrets` module) and real-time entropy analysis to generate, analyze, and manage passwords and passphrases in compliance with OWASP guidelines.

---

## Table of Contents
1. [Core Features](#core-features)
2. [Project Architecture](#project-architecture)
3. [Design Patterns & SOLID Principles](#design-patterns--solid-principles)
4. [Security Guidelines Enforced](#security-guidelines-enforced)
5. [Installation & Requirements](#installation--requirements)
6. [How to Run](#how-to-run)
7. [Running Tests](#running-tests)
8. [Future Enhancements](#future-enhancements)

---

## Core Features

- **Standard Cryptographic Password Generator**: Selectable length (4 to 128) with character pool toggles. Guarantees presence of at least one character from every active pool (OWASP-compliant).
- **Advanced Constraint Filters**: Exclude ambiguous characters (`O, 0, I, l, 1`), filter user-specified characters, prevent consecutive repetitions, and block sequential character strings (e.g. `abc`, `123`, `cba`, `321`).
- **Memorable Passphrase Generator**: XKCD-style passphrase builder using a curated 200-word English list, configurable separators, and secure options to inject digits and special characters.
- **Real-Time Security Auditor**: Computes Shannon entropy, estimates crack times under dictionary/offline attack conditions, identifies vulnerability patterns (keyboard patterns, repeats, sequences), and provides recommendations.
- **Quick Setup Presets**: Instant configuration templates for Website, Banking, WiFi, Email, Developer, and Enterprise systems.
- **Secure Clipboard Buffer**: Auto-clears the clipboard after a user-configured timeout (10, 30, or 60 seconds). Safely checks if the clipboard contents have changed before clearing to preserve user edits.
- **In-Memory Session History**: Lists generated passwords during the current session. Automatically masks items in the table, supports individual deletion, and does not persist passwords to disk.
- **Modern QSS UI Design**: High-performance responsive layouts, premium Dark Mode and Light Mode, styled widgets (sliders, indicators), tooltips, and SVG vector illustrations.

---

## Project Architecture

ShieldPass is constructed using a decoupled, modular OOP layout that cleanly separates the visual presentation (PyQt6 views) from the cryptographic and evaluation engines.

```mermaid
graph TD
    Main[main.py] --> UI[ui.py]
    UI --> Generator[password_generator.py]
    UI --> Strength[strength_checker.py]
    UI --> Settings[settings_manager.py]
    UI --> Clipboard[clipboard_manager.py]
    UI --> History[history_manager.py]
    UI --> Utils[utils.py]
    
    subgraph Core Engines
        Generator
        Strength
    end
    
    subgraph Data & Session Managers
        Settings
        Clipboard
        History
    end
```

### Module Breakdown
- `main.py`: Entry point configuring DPI scaling, system variables, and displaying the application window.
- `ui.py`: Contains the PyQt6 visual templates, layout trees, QSS dark/light stylesheets, and maps UI events to core logic.
- `password_generator.py`: Secure generator using `secrets` to enforce character category distributions, ambiguity filters, and sequential guard blocks.
- `strength_checker.py`: Analyzes characters, calculates entropy ($E = L \log_2 R$), matches keyboard strings, and estimates crack calculations.
- `clipboard_manager.py`: Interacts with system clipboard objects and manages QTimer-based safe clearouts.
- `history_manager.py`: Securely holds session history array buffers in RAM.
- `settings_manager.py`: Saves and retrieves UI/theme profiles to the user's local application directory in JSON format.
- `utils.py`: Contains keyboard maps, common password sequences, standard XKCD wordlists, and a password-filtering secure logger.

---

## Design Patterns & SOLID Principles

- **Single Responsibility Principle (SRP)**: Each class has a distinct role. `PasswordGenerator` is solely responsible for generating passwords, `PasswordStrengthChecker` only inspects passwords, and `SettingsManager` manages preferences.
- **Open/Closed Principle (OCP)**: The strength checks and generation pools are easily extensible. Adding new rules or custom character pools does not require modifying UI modules.
- **Observer Pattern**: PyQt6 Signals and Slots act as an observer structure, binding visual input components dynamically to the evaluation engines.
- **Security Formatter Decorator**: The custom `SecureFormatter` decorates the standard logging stream, filtering raw password strings out of logs.

---

## Security Guidelines Enforced

1. **Cryptographically Secure PRNG**: Utilizes Python's standard `secrets` module, wrapping the operating system's raw entropy source (`/dev/urandom` or Windows CryptGenRandom) rather than standard pseudo-random modules (`random`).
2. **Anti-Leak Clipboard Buffer**: Avoids permanent clipboard remnants by setting a timeout clear. The check `clipboard.text() == last_copied_password` ensures subsequent copied data is never overwritten.
3. **Wipe-on-Close History**: Generated history items reside only in memory. No logs or local settings store plaintext passwords.
4. **OWASP ASVS Standard Alignment**: Guarantees mixed-character sets and warns users if entropy falls below recommended limits.

---

## Installation & Requirements

### Prerequisites
- Python 3.12+ (tested up to 3.13)
- pip

### Dependencies
Install dependencies from `requirements.txt`:
```bash
pip install -r requirements.txt
```

---

## How to Run

Navigate to the project root directory and execute the main entry point:

```bash
python main.py
```

To run the application with full debug logging enabled in the terminal and `app.log` file:
```bash
python main.py --debug
```

---

## Running Tests

ShieldPass comes with a comprehensive suite of unit tests to validate core behaviors. You can run all test cases using:

```bash
python -m unittest discover -s tests
```

---

## Future Enhancements

1. **Password Manager Integration**: Add API endpoints or encrypted file export wrappers to push generated passwords directly to tools like KeepassXC or Bitwarden.
2. **Local Encrypted vault**: Build an optional database vault file encrypted with AES-256-GCM using a master passphrase to store generated credentials permanently.
3. **Advanced Keyboard Grids**: Integrate coordinates mapping for international keyboard layouts (AZERTY, Dvorak) to improve keyboard pattern penalty auditing.
