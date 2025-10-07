# password_strength_analyzer.py
# Simple & unique CDS project – no external libraries required.

import re
import sys

COMMON_PATTERNS = [
    "password", "admin", "qwerty", "letmein", "welcome", "iloveyou",
    "abc123", "111111", "123456", "123456789", "12345678", "pass",
    "user", "guest", "root", "odisha", "india"
]

def has_upper(s):   return any(c.isupper() for c in s)
def has_lower(s):   return any(c.islower() for c in s)
def has_digit(s):   return any(c.isdigit() for c in s)
def has_symbol(s):  return any(not c.isalnum() for c in s)

def consecutive_repeats(s, k=3):
    return re.search(r"(.)\1{" + str(k-1) + r",}", s) is not None

def sequential_keyboard(s, k=4):
    s_lower = s.lower()
    lines = ["abcdefghijklmnopqrstuvwxyz", "qwertyuiopasdfghjklzxcvbnm", "0123456789"]
    for line in lines:
        for i in range(len(line)-k+1):
            if line[i:i+k] in s_lower:
                return True
    return False

def dictionary_hit(s):
    s_low = s.lower()
    return any(w in s_low for w in COMMON_PATTERNS)

def estimate_entropy_bits(s):
    charset = 0
    if has_lower(s): charset += 26
    if has_upper(s): charset += 26
    if has_digit(s): charset += 10
    if has_symbol(s): charset += 33
    if charset == 0: return 0.0
    from math import log2
    return len(s) * log2(charset)

def score_password(pw: str):
    tips = []
    score = 0
    length = len(pw)

    # Length (max 40)
    if length >= 16:  score += 40
    elif length >= 12: score += 32
    elif length >= 10: score += 24
    elif length >= 8:  score += 16
    elif length >= 6:  score += 8

    if length < 12:
        tips.append(f"Increase length to 12–16+ (current: {length}).")

    # Variety (max 30)
    kinds = sum([has_lower(pw), has_upper(pw), has_digit(pw), has_symbol(pw)])
    score += [0, 5, 15, 25, 30][kinds]
    if kinds <= 2:
        tips.append("Mix UPPER/lowercase, digits, and symbols.")

    # Bonuses
    if has_upper(pw) and has_lower(pw): score += 4
    if has_digit(pw) and has_symbol(pw): score += 3

    # Penalties (max -37)
    penalty = 0
    if dictionary_hit(pw):
        penalty += 15
        tips.append("Avoid common words/phrases (e.g., 'password', 'admin').")

    if sequential_keyboard(pw):
        penalty += 8
        tips.append("Avoid sequences like abcd, 1234, qwer.")

    if consecutive_repeats(pw):
        penalty += 6
        tips.append("Avoid repeating the same character many times.")

    if kinds == 1:
        penalty += 8
        tips.append("Use a mix of character types (not just one kind).")

    if len(sys.argv) > 1:
        user = sys.argv[1].lower()
        if user and user in pw.lower():
            penalty += 10
            tips.append("Do not include your name/ID in the password.")

    score = max(0, min(100, score - penalty))

    if score >= 85: label = "Very Strong"
    elif score >= 70: label = "Strong"
    elif score >= 50: label = "Medium"
    elif score >= 30: label = "Weak"
    else: label = "Very Weak"

    entropy = estimate_entropy_bits(pw)

    return {
        "score": score,
        "label": label,
        "length": length,
        "kinds": kinds,
        "entropy_bits": round(entropy, 1),
        "tips": tips
    }

def pretty_report(pw, report):
    print("\n=== Password Strength Report ===")
    print(f"Password: {'*' * len(pw)}  (length: {report['length']})")
    print(f"Score   : {report['score']} / 100  →  {report['label']}")
    print(f"Entropy : ~{report['entropy_bits']} bits (rough)")
    print("\nWhy this score:")
    print(f"• Character variety types: {report['kinds']} of 4 (lower/upper/digit/symbol)")
    if report['tips']:
        print("\nHow to improve:")
        for t in report['tips']:
            print(f"- {t}")
    else:
        print("- Looks great! Keep it unique and long.")
    print("\nGood practice: use a passphrase like 'river-kiwi-iron-planet-93'.")

def main():
    print("Password Strength Analyzer (no data is stored)")
    print("Tip: You can pass a username/email as argument to check similarity.")
    print("Example: python password_strength_analyzer.py sanket\n")
    while True:
        pw = input("Enter a password (or 'q' to quit): ").strip()
        if pw.lower() == 'q':
            break
        if not pw:
            print("Please type something.\n")
            continue
        report = score_password(pw)
        pretty_report(pw, report)
        print()

if __name__ == "__main__":
    main()