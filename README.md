# Apple Passwords to Bitwarden 🔑

Two small Python scripts for moving house with your passwords: one turns the CSV file that Apple Passwords exports into a CSV file that Bitwarden can import, the other throws out the duplicates.

**Made with** Python 3, only the standard library. Both scripts work on your own machine and send nothing anywhere.

## Run it

```bash
git clone https://github.com/RolandMarton/python-format-apple-csv-to-bitwarden-csv.git
cd python-format-apple-csv-to-bitwarden-csv
python3 convert.py ~/my_apple_export.csv ~/for_bitwarden.csv
```

The names of the two files are yours to choose. `convert.py` writes over the second one if it is already there.

Too many copies of the same login? Then one more step:

```bash
python3 merge.py ~/for_bitwarden.csv ~/for_bitwarden_clean.csv
```

Two entries are the same when the address, the user name and the password all match. One of them stays, if possible the one without an email address in its name. It takes over the notes, custom fields, folder and one-time code that only the others had. If two of them carry different one-time codes, both stay and the script says so: look at those by hand. `merge.py` never writes over a file: it adds `_1`, `_2` to the name instead.

In Bitwarden choose **Bitwarden (csv)** as the file format. Their own guide: [Import data](https://bitwarden.com/help/import-data/).

## After the import, please

**Every one of these CSV files holds all your passwords in plain, readable text.** So:

1. Look into Bitwarden and see that everything arrived.
2. **Check the one-time codes by themselves.** The script hands them over exactly as Apple wrote them. For each login that has one, compare the six digits in Bitwarden with those in Apple Passwords before you delete anything there.
3. Delete the Apple export and every file the scripts made, then empty the trash.
4. Keep your real files out of this folder, so that no `git add` ever picks them up. The two CSV files that are here hold made-up entries, only to show the columns.

One small thing: spaces at the start or the end of a password are cut off. If yours has one, fix it by hand.
