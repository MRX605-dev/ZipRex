# ZipRex

```
  ███████╗██╗██████╗ ██████╗ ███████╗██╗  ██╗
  ╚══███╔╝██║██╔══██╗██╔══██╗██╔════╝╚██╗██╔╝
    ███╔╝ ██║██████╔╝██████╔╝█████╗   ╚███╔╝ 
   ███╔╝  ██║██╔═══╝ ██╔══██╗██╔══╝   ██╔██╗ 
  ███████╗██║██║     ██║  ██║███████╗██╔╝ ██╗
  ╚══════╝╚═╝╚═╝     ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
```

<p align="center">
  <b>Forgot it? ZipRex gets it back.</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-1.0.0-blue?style=for-the-badge&logo=github" alt="Version">
  <img src="https://img.shields.io/badge/Python-3.7%2B-yellow?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Platform-Linux%20%7C%20Termux%20%7C%20macOS%20%7C%20Windows-brightgreen?style=for-the-badge" alt="Platform">
  <img src="https://img.shields.io/badge/License-MIT-red?style=for-the-badge" alt="License">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/ZIP-ZipCrypto%20%7C%20AES-orange?style=flat-square&logo=7zip&logoColor=white" alt="ZIP Support">
  <img src="https://img.shields.io/badge/Attack-Wordlist%20%7C%20Brute%20%7C%20Pattern%20%7C%20Hybrid-purple?style=flat-square" alt="Attacks">
  <img src="https://img.shields.io/badge/Resume-Supported-success?style=flat-square" alt="Resume">
  <img src="https://img.shields.io/badge/Auto--Update-Yes-informational?style=flat-square" alt="Auto Update">
  <a href="https://github.com/MRX605-dev/ZipRex"><img src="https://img.shields.io/github/stars/MRX605-dev/ZipRex?style=flat-square&logo=github" alt="Stars"></a>
  <a href="https://github.com/MRX605-dev/ZipRex/fork"><img src="https://img.shields.io/github/forks/MRX605-dev/ZipRex?style=flat-square&logo=github" alt="Forks"></a>
</p>

**ZipRex** is a modern terminal-based **ZIP password recovery** tool created by **[MRX605](https://github.com/MRX605-dev)**.  
It is designed for people who have forgotten the password of their **own** ZIP archives and need a practical way to recover it.

Works on **Linux**, **Termux (Android)**, **macOS** and **Windows.**

---

## Legal Notice

ZipRex is intended **only** for recovering passwords of ZIP files that **you own**.

On first launch the tool requires you to confirm:

```
Type 'I OWN THIS FILE' to continue
```

Using this tool against archives you do not own or without authorization is illegal.  
The developer accepts no responsibility for misuse.

---

## Features

| Feature | Description |
|---------|-------------|
| **Wordlist Attack** | Try passwords from any wordlist file you provide |
| **Common → Deeper** | Try the most common passwords first, then continue with a full wordlist |
| **Digit Brute-Force** | Enter a length (e.g. 4) → tries `0000` to `9999`. Works for any length |
| **Letter Brute-Force** | Pure letter combinations (`aaaa`…`zzzz`, `AAAA`…`ZZZZ`, or both) |
| **Date Attack** | Year range (e.g. 2000–2026) → tries many date formats (`01012000`, `2000-01-01`, `20000101`, etc.) |
| **Pattern / Mask Attack** | Use `?d` (digit), `?l` (lower), `?u` (upper), `?a` (letter), `?s` (symbol). Example: `?l?l?l?d?d?d` |
| **Letter + Digit Combos** | Styles: `letter_digit` (`aaa000`), `digit_letter` (`000aaa`), `mixed` |
| **Name + Year Combos** | Give a name + year range → tries `mrx2000`, `2000mrx`, `MRX_2000`, `mrx@2026`, full dates, etc. |
| **Hybrid Wordlist** | Take a wordlist and automatically append numbers / common symbols |
| **Wordlist Generator** | Create a custom wordlist from hints you remember (name, year, pet, etc.) |
| **Pause & Resume** | Press `Ctrl+C` during an attack → state is saved. Resume later from the exact point |
| **Live Stats** | Shows attempts, speed (passwords/sec) and estimated time remaining |
| **Encryption Detection** | Detects whether the ZIP is unprotected, ZipCrypto or AES |
| **Auto-Update** | Checks GitHub for a newer version and can update itself |
| **Password Saving** | When a password is found it is written to `found_password.txt` |
| **Multi-Core Engine** | Brute-force and dictionary attacks are split across all CPU cores in parallel |
| **Search Order** | Digit/letter/combo attacks can run ascending, descending, middle-out, or shuffled |

---

## Project Structure

```
ZipRex/
├── ziprex.py                 # Entry point launcher
├── requirements.txt
├── VERSION
├── install.sh
├── README.md
└── ziprex/                   # Main package
    ├── __init__.py
    ├── __main__.py           # python -m ziprex
    ├── constants.py          # Version, author, paths, common passwords
    ├── core/
    │   ├── __init__.py
    │   ├── detector.py       # Encryption detection & password testing
    │   ├── engine.py         # Attack engine (progress, ETA, pause)
    │   └── state.py          # Save / load / clear resume state
    ├── attacks/
    │   ├── __init__.py
    │   ├── wordlist.py       # Dictionary, common, hybrid attacks
    │   ├── brute.py          # Digit, letter, letter+digit brute-force
    │   ├── pattern.py        # Mask / pattern attack
    │   ├── dates.py          # Date range attack
    │   ├── name_year.py      # Name + year combinations
    │   └── resume.py         # Resume previous attack
    ├── ui/
    │   ├── __init__.py
    │   ├── colors.py         # Colored terminal helpers
    │   ├── banner.py         # ASCII banner & clear
    │   └── menu.py           # Interactive main menu
    └── utils/
        ├── __init__.py
        ├── config.py         # Config + first-run disclaimer
        ├── update.py         # GitHub auto-update
        └── wordlist_gen.py   # Generate wordlist from hints
```

---

## Requirements

- Python 3.7+
- `pyzipper` (AES + ZipCrypto support)
- `colorama` (colored terminal output)
- `requests` (update checker)
- `tqdm` (optional progress helpers)

---

## Installation

### Linux / macOS

```bash
git clone https://github.com/MRX605-dev/ZipRex.git
cd ZipRex
pip3 install -r requirements.txt
python3 ziprex.py
```

### Termux (Android)

```bash
pkg update -y && pkg install python git -y
git clone https://github.com/MRX605-dev/ZipRex.git
cd ZipRex
pip install -r requirements.txt
python ziprex.py
```

### One-liner (after clone)

```bash
pip install pyzipper colorama requests tqdm && python3 ziprex.py
```

### Alternative entry points

```bash
python3 ziprex.py          # launcher script
python3 -m ziprex          # package mode
```

---

## Usage

Simply run:

```bash
python3 ziprex.py
```

You will see the banner and the main menu:

```
1.  Wordlist Attack
2.  Common Passwords → Deeper
3.  Digit Brute-Force (by length)
4.  Letter Brute-Force
5.  Date Attack
6.  Pattern Attack (?d ?l ?u ?a ?s)
7.  Letter + Digit Combos
8.  Name + Year Combos
9.  Hybrid Wordlist (words + numbers/symbols)
10. Generate Wordlist from Hints
11. Resume Previous Attack
12. Check for Updates
13. About / Help
0.  Exit
```

### Examples

**1. Wordlist attack**

```
Select option: 1
Path to ZIP file: /sdcard/backup.zip
Wordlist path: /sdcard/rockyou.txt
```

**2. 4-digit PIN**

```
Select option: 3
Path to ZIP file: secret.zip
Digit length (e.g. 4 for 0000-9999): 4
```

**3. Pattern (aaa000 → zzz999 style)**

```
Select option: 6
Enter pattern: ?l?l?l?d?d?d
```

**4. Name + Year**

```
Select option: 8
Name / base word: mrx
Start year: 2000
End year: 2026
```

**5. Generate a custom wordlist from memory**

```
Select option: 10
Enter hints separated by comma: mrx,2005,fluffy,home
Output file [generated_wordlist.txt]: mylist.txt
```

Then use option 1 or 9 with the generated file.

**6. Resume after Ctrl+C**

```
Select option: 11
```

ZipRex will continue from the last password it was testing.

---

## Pattern Reference

| Token | Meaning              | Example characters      |
|-------|----------------------|-------------------------|
| `?d`  | Digit                | 0-9                     |
| `?l`  | Lowercase letter     | a-z                     |
| `?u`  | Uppercase letter     | A-Z                     |
| `?a`  | Any letter           | a-zA-Z                  |
| `?s`  | Symbol               | !@#$%^&* etc.           |
| `?`   | Letter or digit      | a-zA-Z0-9               |

Literal characters can be mixed freely:

```
pass?d?d?d        → pass000 … pass999
Admin?s?d?d       → Admin!00 … Admin~99
```

---

## Output Files

| File                    | Purpose                                      |
|-------------------------|----------------------------------------------|
| `found_password.txt`    | Appends every recovered password with timestamp and ZIP path |
| `.ziprex_state.json`    | Internal resume state (created on Ctrl+C)    |
| `.ziprex_config.json`   | Stores disclaimer acceptance                 |
| `generated_wordlist.txt`| Default output of the hint-based generator   |

---

## Performance Notes

- Pure-Python attacks (especially AES) are slower than native tools such as Hashcat or John the Ripper.
- For very large keyspaces prefer short lengths, good wordlists, or patterns that reduce the search space.
- Digit and short letter attacks are practical on a phone.
- Use `Ctrl+C` freely — progress is saved.

---

## Auto-Update

ZipRex checks the `VERSION` file on the GitHub repository at startup (silently) and when you choose option 12.

If a newer version is found you can let the tool replace `ziprex.py` automatically.

---

## Credits

<p align="center">
  <a href="https://github.com/MRX605-dev">
    <img src="https://img.shields.io/badge/Developer-MRX605-black?style=for-the-badge&logo=github&logoColor=white" alt="Developer">
  </a>
  <a href="https://github.com/MRX605-dev/ZipRex">
    <img src="https://img.shields.io/badge/Repo-ZipRex-blue?style=for-the-badge&logo=github" alt="Repo">
  </a>
  <img src="https://img.shields.io/badge/Tagline-Forgot%20it%3F%20ZipRex%20gets%20it%20back.-magenta?style=for-the-badge" alt="Tagline">
</p>

| | |
|:--|:--|
| **Developer** | [MRX605](https://github.com/MRX605-dev) |
| **Repository** | [github.com/MRX605-dev/ZipRex](https://github.com/MRX605-dev/ZipRex) |
| **Tagline** | *Forgot it? ZipRex gets it back.* |

---

## Support the Project

If ZipRex helped you recover your own ZIP password, you can support the developer.

<p align="center">
  <img src="https://img.shields.io/badge/Buy%20Me%20a%20Coffee-USDT%20(TRC20)-yellow?style=for-the-badge&logo=tether&logoColor=white" alt="Buy Me a Coffee">
</p>

**USDT (TRC20) — Tron Network**

```
TC94mEK4D9i8yeciMCGzYrTycAC5rdqSpL
```

<p align="center">
  <img src="https://img.shields.io/badge/Network-TRON%20(TRC20)-red?style=flat-square&logo=tron&logoColor=white" alt="Network">
  <img src="https://img.shields.io/badge/Token-USDT-26A17B?style=flat-square&logo=tether&logoColor=white" alt="Token">
</p>

> Only send **USDT on the Tron (TRC20)** network to this address.  
> Sending other tokens or using a different network may result in permanent loss of funds.

❤️ Thank you for your support.