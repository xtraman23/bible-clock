# Pravi app/src/main/assets/verses.tsv: za svako vreme (sat 1-24, minut 0-59) do 8 stihova "poglavlje:stih" iz različitih knjiga.
# Vidžet svaki dan uzima sledeći od njih (Matej, Marko, Luka, Jovan, ...). Izvor: git clone https://github.com/dejanpls/biblija
# Upotreba: python3 tools/build_verses.py [--latin]   (izvor: biblija/ = Daničić–Karadžić, javno vlasništvo)
import json, sys
LATIN = "--latin" in sys.argv
SRC = "biblija"
F = ("Genesis,Exodus,Leviticus,Numbers,Deuteronomy,Joshua,Judges,Ruth,I Samuel,II Samuel,I Kings,II Kings,"
 "I Chronicles,II Chronicles,Ezra,Nehemiah,Esther,Job,Psalms,Proverbs,Ecclesiastes,Song of Solomon,Isaiah,"
 "Jeremiah,Lamentations,Ezekiel,Daniel,Hosea,Joel,Amos,Obadiah,Jonah,Micah,Nahum,Habakkuk,Zephaniah,Haggai,"
 "Zechariah,Malachi,Matthew,Mark,Luke,John,Acts,Romans,I Corinthians,II Corinthians,Galatians,Ephesians,"
 "Philippians,Colossians,I Thessalonians,II Thessalonians,I Timothy,II Timothy,Titus,Philemon,Hebrews,James,"
 "I Peter,II Peter,I John,II John,III John,Jude,Revelation of John").split(",")
# Knjige iz kojih se stihovi biraju prvo (lakše za čitanje); ako ih nema, uzima se bilo koja knjiga.
PREFER = {"Psalms","Proverbs","Isaiah","Ecclesiastes","Matthew","Mark","Luke","John","Acts","Romans",
 "I Corinthians","II Corinthians","Galatians","Ephesians","Philippians","Colossians","Hebrews","James","I John"}
GOSPELS = {"Matthew","Mark","Luke","John"}
CAP = 8  # najviše stihova po vremenu
idx = json.load(open(f"{SRC}/bible_index.json"))["books"]
key = "latin" if LATIN else "cyrillic"
C, L = "АБВГДЂЕЖЗИЈКЛЉМНЊОПРСТЋУФХЦЧЏШ", ["A","B","V","G","D","Đ","E","Ž","Z","I","J","K","L","Lj","M","N","Nj","O","P","R","S","T","Ć","U","F","H","C","Č","Dž","Š"]
T = {**{c: l for c, l in zip(C, L)}, **{c.lower(): l.lower() for c, l in zip(C, L)}}
tr = lambda s: "".join(T.get(ch, ch) for ch in s) if LATIN else s
data, cand, maxv = {}, {}, {}
for i, b in enumerate(idx):
    for c in range(1, 25):
        if c > b["chapters"]: break
        for v in json.load(open(f"{SRC}/books/{F[i]}/{c}.json"))["verses"]:
            t = " ".join(v["text"].split()); data[(i, c, v["verse"])] = t
            if v["verse"] <= 59: cand.setdefault((c, v["verse"]), []).append(i)
        maxv[c] = max(maxv.get(c, 0), len(json.load(open(f"{SRC}/books/{F[i]}/{c}.json"))["verses"]))
def pick(c, v):
    v = min(v, max(x for (cc, x) in cand if cc == c))          # ako takvog stiha nema, najbliži raniji
    L0 = cand[(c, v)]
    ok = [i for i in L0 if 30 <= len(data[(i, c, v)]) <= 240]
    pool = [i for i in ok if F[i] in PREFER]
    if len(pool) < 3: pool = ok if len(ok) >= 3 else L0
    core = [i for i in pool if F[i] in GOSPELS]                # jevanđelja uvek ulaze
    rest = [i for i in pool if i not in core]
    room = CAP - len(core)
    if len(rest) > room: rest = [rest[int(k * len(rest) / room)] for k in range(room)]
    return sorted(core + rest), c, v
rows, fb, n = [], 0, 0
for c in range(1, 25):
    for m in range(60):                                         # :00 koristi stih 1 (stih 0 ne postoji)
        ids, cc, v = pick(c, m if m else 1)
        fb += (cc, v) != (c, m) and m != 0
        for i in ids:
            rows.append(f"{c*100+m}\t{tr(idx[i]['name'][key])} {cc}:{v}\t{tr(data[(i, cc, v)])}")
open("app/src/main/assets/verses.tsv", "w", encoding="utf-8").write("\n".join(rows) + "\n")
print(len(rows), "stihova za 1440 vremena;", fb, "vremena bez tačnog stiha (zamena)")
