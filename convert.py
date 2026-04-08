"""
Apple Passwords CSV → Bitwarden CSV Converter
Usage: python apple_to_bitwarden.py input.csv output.csv
"""

import csv
import sys
 
APPLE_FIELDS   = ["Title", "URL", "Username", "Password", "Notes", "OTPAuth"]
BITWARDEN_FIELDS = [
    "folder", "favorite", "type", "name", "notes",
    "fields", "reprompt", "login_uri", "login_username",
    "login_password", "login_totp",
]
 
def convert(input_path: str, output_path: str) -> int:
    converted = 0
 
    with open(input_path, newline="", encoding="utf-8") as infile, \
         open(output_path, "w", newline="", encoding="utf-8") as outfile:
 
        reader = csv.DictReader(infile)
        writer = csv.DictWriter(outfile, fieldnames=BITWARDEN_FIELDS)
        writer.writeheader()
 
        for row in reader:
            # OTPAuth field from Apple contains the full otpauth:// URI — Bitwarden
            # wants just the TOTP seed/secret, so we pass it through as-is and let
            # Bitwarden parse what it can. You can strip the URI prefix if needed.
            writer.writerow({
                "folder":           "",
                "favorite":         "",
                "type":             "login",
                "name":             row.get("Title", "").strip(),
                "notes":            row.get("Notes", "").strip(),
                "fields":           "",
                "reprompt":         "0",
                "login_uri":        row.get("URL", "").strip(),
                "login_username":   row.get("Username", "").strip(),
                "login_password":   row.get("Password", "").strip(),
                "login_totp":       row.get("OTPAuth", "").strip(),
            })
            converted += 1
 
    return converted
 
def main():
    if len(sys.argv) != 3:
        print("Usage: python apple_to_bitwarden.py apple_export.csv bitwarden_export.csv")
        sys.exit(1)
 
    input_path  = sys.argv[1]
    output_path = sys.argv[2]
 
    try:
        count = convert(input_path, output_path)
        print(f"✓ Converted {count} entries → {output_path}")
    except FileNotFoundError:
        print(f"✗ File not found: {input_path}")
        sys.exit(1)
    except Exception as e:
        print(f"✗ Error: {e}")
        sys.exit(1)
 
if __name__ == "__main__":
    main()

# To use this run 
# python3 convert.py apple_export.csv formatted_export.csv