import csv
import json
import os
import re

SRC_CSV = "/Users/robgale/Documents/Newport Street Directory Project/data.csv"
WORK_DIR = "/Users/robgale/.gemini/antigravity/scratch/victoria-place-stitch"
OUT_JSON = os.path.join(WORK_DIR, "site", "data", "houses.json")

FORENAME_MAP = {
    "Ab": "Abraham", "Abig": "Abigail", "Abr": "Abraham", "Abra": "Abraham",
    "Ad": "Adelard", "Adr": "Adrian", "Agn": "Agnes", "Alb": "Albert", "Albt": "Albert",
    "Alc": "Alice", "Alex": "Alexander", "Ale": "Alethea", "Alf": "Alfred", "Alfd": "Alfred",
    "Alph": "Alphonse", "Am": "Amanda", "Amb": "Ambrose", "And": "Andrew", "Andw": "Andrew",
    "Ang": "Angeline", "An": "Anne", "Ani": "Annie", "Ant": "Antoine", "Anth": "Anthony",
    "Anthy": "Anthony", "Arch": "Archibald", "Archd": "Archibald", "Art": "Arthur",
    "Arth": "Arthur", "Aud": "Audrey", "Aug": "August", "Balt": "Balthazar",
    "Barb": "Barbara", "Bart": "Bartholomew", "Barth": "Barthelemy", "Bea": "Beatrice",
    "Ben": "Benjamin", "Benj": "Benjamin", "Bern": "Bernard", "Brid": "Bridget",
    "Car": "Caroline", "Cath": "Catherine", "Cathne": "Catherine", "Charlt": "Charlotte",
    "Chals": "Charles", "Chas": "Charles", "Chs": "Charles", "Chris": "Christopher",
    "Clem": "Clement", "Clif": "Clifford", "Clifd": "Clifford", "Cons": "Constance",
    "Const": "Constance", "Corn": "Cornelius", "Cor’us": "Cornelius", "Cuthbt": "Cuthbert",
    "Dan": "Daniel", "Danl": "Daniel", "Dav": "David", "Deb": "Deborah",
    "Delbt": "Delbert", "Den": "Dennis", "Dom": "Dominique", "Don": "Donald",
    "Dor": "Dorothy", "Doug": "Douglas", "Dy": "Dorothy", "Eben": "Ebenezer",
    "Ed": "Edward", "Edm": "Edmund", "Edw": "Edward", "Edwd": "Edward", "Edw-d": "Edward",
    "Edw-d.": "Edward", "Edw.d": "Edward", "Elis": "Elisabeth",
    "Eliz": "Elizabeth", "Eliza": "Elizabeth", "Elizh": "Elizabeth", "Elizth": "Elizabeth",
    "Elnr": "Eleanor", "Em": "Emma", "Eml": "Emily", "Ern": "Ernest",
    "Esth": "Esther", "Etne": "Etienne", "Euc": "Euclide", "Eug": "Eugene",
    "Eugne": "Eugene", "Eus": "Eustace", "Ezek": "Ezekiel", "Fel": "Felicite",
    "Ferd": "Ferdinand", "Fern": "Fernand", "Flo": "Florence", "Flor": "Florence",
    "Fra": "Francis", "Fran": "Frances", "Fred": "Frederick", "Fredk": "Frederick",
    "Fs": "Francis", "Frs": "Francis", "Frs. X": "François-Xavier", "Gab": "Gabrielle",
    "Gen": "Genevieve", "Geo": "George", "Geof": "Geoffrey", "Ger": "Gerald",
    "Germ": "Germaine", "Gert": "Gertrude", "Gilbt": "Gilbert", "Godf": "Godfrey",
    "Graz": "Graziella", "Grif": "Griffith", "Gul": "William", "Guliel": "William",
    "Gwen": "Gwendolyn", "Han": "Hannah", "Har": "Harold", "Hel": "Helen",
    "Hen": "Henry", "Henr": "Henriette", "Hep": "Hephzibah", "Herb": "Herbert",
    "Herbt": "Herbert", "Hest": "Hester", "Hon": "Honour", "Hub": "Hubert",
    "Hubt": "Hubert", "Hum": "Humphrey", "Humy": "Humphrey", "Hy": "Henry",
    "Ioh": "John", "Ir": "Irene", "Isab": "Isabel", "Isb": "Isabel", "Ja": "James",
    "Jabus": "James", "Jac": "James", "Jacq": "Jacques", "J. Bte": "Jean-Baptiste",
    "Jas": "James", "Jean": "Jean", "Jer": "Jeremiah", "Jere": "Jeremiah",
    "Jerh": "Jeremiah", "Jermh": "Jeremiah", "Jn": "John", "Jne": "Jeanne",
    "Jno": "John", "Jnthn": "Jonathan", "Jon": "Jonathan", "Jone": "Joan",
    "Jos": "Joseph", "Josh": "Joshua", "Jro": "Jerome", "Jsph": "Joseph",
    "Jud": "Judith", "Jul": "Julian", "Kath": "Katherine", "Ken": "Kenneth",
    "Lan": "Lancelot", "Lau": "Laurence", "Lawr": "Lawrence", "Len": "Leonard",
    "Leo": "Leopold", "Leon": "Leonard", "Let": "Letitia", "Ls": "Louis",
    "Lse": "Louise", "Luc": "Lucian", "Lyd": "Lydia", "Mad": "Madeleine",
    "Marc": "Marcelline", "Marg": "Margaret", "Margt": "Margaret", "Margy": "Margery",
    "Marm": "Marmaduke", "Mart": "Martha", "Mat": "Matthew", "Math": "Mathias",
    "Mathw": "Matthew", "Matt": "Matthew", "Mau": "Maurice", "Mgt": "Margaret",
    "Mic": "Michael", "Mich": "Michael", "Michl": "Michael", "Mill": "Millicent",
    "My": "Mary", "Nap": "Napoleon", "Nar": "Narcisse", "Nath": "Nathaniel",
    "Nathl": "Nathaniel", "Naz": "Nazaire", "Neh": "Nehemiah", "Nic": "Nicholas",
    "Nich": "Nicholas", "Nicho": "Nicholas", "Nichs": "Nicholas", "Ns": "Nicholas",
    "Oct": "Octave", "Ol": "Oliver", "Pama": "Pamelia", "Pat": "Patrick",
    "Patk": "Patrick", "Pen": "Penelope", "Pet": "Peter", "Ph": "Phillip",
    "Phil": "Phillip", "Phin": "Phineas", "Phyl": "Phyllis", "Pre": "Pierre",
    "Prisc": "Priscilla", "Pru": "Prudence", "Rach": "Rachel", "Ray": "Raymond",
    "Rayd": "Raymond", "Reb": "Rebecca", "Reba": "Rebecca", "Reg": "Reginald",
    "Regd": "Reginald", "Ric": "Richard", "Rich": "Richard", "Richd": "Richard",
    "Richdus": "Richard", "Robt": "Robert", "Rodk": "Roderick", "Rog": "Roger",
    "Rol": "Roland", "Ron": "Ronald", "Rowl": "Rowland", "Rph": "Ralph",
    "Sam": "Samuel", "Saml": "Samuel", "Sar": "Sarah", "Sid": "Sidney",
    "Silv": "Sylvester", "Sim": "Simon", "Sol": "Solomon", "Stan": "Stanley",
    "Steph": "Stephen", "Sus": "Susan", "Susna": "Susannah", "Suz": "Suzanne",
    "Syd": "Sydney", "Tam": "Thomasin", "Teles": "Telesphore", "Theo": "Theodore",
    "Ther": "Therese", "Tho": "Thomas", "Thos": "Thomas", "Ths": "Thomas",
    "Tim": "Timothy", "Tous": "Toussaint", "Tristm": "Tristram", "Urs": "Ursula",
    "Val": "Valentine", "Vic": "Victor", "Vinc": "Vincent", "Virg": "Virginia",
    "Walt": "Walter", "Wilf": "Wilfred", "Wilfd": "Wilfred", "Wm": "William",
    "Xpher": "Christopher", "Xpr": "Christopher", "Xtianus": "Christian",
    "Xtopherus": "Christopher", "Zach": "Zachariah",
}


def expand_forename(forename):
    if not forename:
        return ""
    out = []
    for word in forename.split(" "):
        clean_word = re.sub(r"(\w+)-(\w+)", r"\1\2", re.sub(r"\.$", "", word)).strip()
        if word in FORENAME_MAP:
            out.append(FORENAME_MAP[word])
        elif clean_word in FORENAME_MAP:
            out.append(FORENAME_MAP[clean_word])
        else:
            out.append(word)
    return " ".join(out)


def clean_str(s):
    return re.sub(r"\s+", " ", (s or "").strip())


def format_name(forename, surname):
    fn = expand_forename(clean_str(forename))
    sn = clean_str(surname)
    if fn and sn:
        return f"{fn} {sn}"
    return sn or fn


def norm_key(name):
    return re.sub(r"[^a-z0-9]+", " ", name.lower()).strip()


def main():
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    by_house = {n: [] for n in range(1, 13)}

    with open(SRC_CSV, newline="", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if clean_str(row.get("street")).lower() != "victoria place":
                continue
            raw_num = clean_str(row.get("house_number"))
            if raw_num == "4-5":
                targets = [4]
            elif raw_num.isdigit() and 1 <= int(raw_num) <= 12:
                targets = [int(raw_num)]
            else:
                continue

            year_str = clean_str(row.get("year"))
            if not year_str.isdigit():
                continue
            year = int(year_str)

            name = format_name(row.get("forename"), row.get("surname"))
            trade = clean_str(row.get("trade"))
            bname = clean_str(row.get("building_name"))
            if not name and not trade and not bname:
                continue

            for h in targets:
                by_house[h].append({
                    "year": year,
                    "name": name or bname or "Unnamed occupant",
                    "trade": trade,
                    "building_name": bname,
                    "raw_num": raw_num,
                })

    result = {}
    for h in range(1, 13):
        rows = sorted(by_house[h], key=lambda r: (r["year"], r["name"]))
        # Merge consecutive/nearby appearances of the same person (within <= 12 years gap)
        merged = []
        for r in rows:
            key = norm_key(r["name"])
            matched = None
            for m in reversed(merged):
                if m["_key"] == key and (r["year"] - m["last_year"]) <= 12:
                    matched = m
                    break
            if matched:
                matched["last_year"] = max(matched["last_year"], r["year"])
                if r["trade"] and len(r["trade"]) > len(matched["role"]):
                    matched["role"] = r["trade"]
                if r["building_name"] and not matched["building_name"]:
                    matched["building_name"] = r["building_name"]
                matched["years"].add(r["year"])
            else:
                merged.append({
                    "_key": key,
                    "first_year": r["year"],
                    "last_year": r["year"],
                    "years": {r["year"]},
                    "name": r["name"],
                    "role": r["trade"],
                    "building_name": r["building_name"],
                })

        occupants = []
        for m in merged:
            era = (
                f"{m['first_year']}"
                if m["first_year"] == m["last_year"]
                else f"{m['first_year']} – {m['last_year']}"
            )
            note = m["building_name"] or ""
            occupants.append({
                "era": era,
                "name": m["name"],
                "role": m["role"] or "Resident",
                "note": note,
            })

        result[str(h)] = {
            "subtitle": f"Directory Records (1848–{merged[-1]['last_year']})" if merged else "Occupant Chronicle",
            "occupants": occupants,
        }
        print(f"No. {h:2d}: {len(rows):2d} raw rows -> {len(occupants):2d} chronicle entries")

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"Wrote {OUT_JSON}")


if __name__ == "__main__":
    main()
