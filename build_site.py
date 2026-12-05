import html as html_lib
import os

WORK_DIR = "/Users/robgale/.gemini/antigravity/scratch/victoria-place-stitch"
OUT_DIR = os.path.join(WORK_DIR, "output")
SITE_DIR = os.path.join(WORK_DIR, "site")
os.makedirs(SITE_DIR, exist_ok=True)

with open(os.path.join(OUT_DIR, "victoria_place_north_elevation.svg"), encoding="utf-8") as f:
    north_svg = f.read()

with open(os.path.join(OUT_DIR, "victoria_place_south_elevation.svg"), encoding="utf-8") as f:
    south_svg = f.read()

# Structured occupant & advert data for each house (edit here to populate real history)
HOUSE_DATA = {
    6: {
        "subtitle": "Corner House (North-West)",
        "occupants": [
            {
                "era": "1851 – 1864",
                "name": "Thomas Evans & Sons",
                "role": "Master Tailor & Woollen Draper",
                "note": "Operated a tailoring and mourning-order business from the ground floor parlour before expanding.",
                "advert": {
                    "src": "assets/sample_advert.svg",
                    "caption": "Monmouthshire Merlin, 1864",
                },
            },
            {
                "era": "1881 – 1901",
                "name": "Dr. Arthur Rees",
                "role": "Physician & Surgeon",
                "note": "Maintained consulting rooms with a separate side-bell for evening calls.",
            },
            {
                "era": "1920s",
                "name": "Miss Clara Griffiths",
                "role": "Music Teacher",
                "note": "Gave pianoforte lessons in the first-floor drawing room overlooking the street.",
            },
        ],
    },
    5: {
        "subtitle": "Louvered-Window Residence",
        "occupants": [
            {
                "era": "1861 – 1878",
                "name": "Capt. William Morgan",
                "role": "Master Mariner",
                "note": "Retired coastal trader connected with Newport Docks.",
            },
            {
                "era": "1891",
                "name": "Davies Sisters",
                "role": "Milliners & Dressmakers",
                "note": "Employed three apprentices on the upper floors.",
            },
        ],
    },
}


def render_card(n):
    data = HOUSE_DATA.get(n)
    if data:
        subtitle = html_lib.escape(data["subtitle"])
        rows = []
        for occ in data["occupants"]:
            advert_html = ""
            if "advert" in occ:
                adv_src = html_lib.escape(occ["advert"]["src"])
                adv_cap = html_lib.escape(occ["advert"]["caption"])
                advert_html = f"""
                <button class="advert-btn" type="button" data-advert-src="{adv_src}" data-advert-title="No. {n} Victoria Place — {adv_cap}">
                  <img src="{adv_src}" alt="{adv_cap}" loading="lazy" />
                  <span class="advert-caption"><span>{adv_cap}</span><span>Click to enlarge &nearr;</span></span>
                </button>"""
            rows.append(f"""              <li class="chronicle-item">
                <span class="chronicle-era">{html_lib.escape(occ["era"])}</span>
                <span class="chronicle-name">{html_lib.escape(occ["name"])}</span>
                <span class="chronicle-role">{html_lib.escape(occ["role"])}</span>
                <p class="chronicle-note">{html_lib.escape(occ["note"])}</p>{advert_html}
              </li>""")
        chronicle_html = "\n".join(rows)
    else:
        subtitle = "Occupant Chronicle"
        chronicle_html = f"""              <li class="chronicle-item">
                <span class="chronicle-era">c. 1851</span>
                <span class="chronicle-name">[First Occupant Name]</span>
                <span class="chronicle-role">[Trade or Profession]</span>
                <p class="chronicle-note">Add census details, trade directory entries, or an advert clipping for No. {n}.</p>
              </li>
              <li class="chronicle-item">
                <span class="chronicle-era">c. 1891</span>
                <span class="chronicle-name">[Later Occupant Name]</span>
                <span class="chronicle-role">[Trade or Profession]</span>
                <p class="chronicle-note">Add subsequent residents and household notes here.</p>
              </li>"""

    return f"""          <article class="house-card" data-house="{n}" id="card-house-{n}">
            <span class="house-number">No. {n} Victoria Place</span>
            <h3>{subtitle}</h3>
            <ol class="chronicle">
{chronicle_html}
            </ol>
          </article>"""


def make_cards(house_nums):
    return "\n".join(render_card(n) for n in house_nums)


html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Victoria Place — Newport Cornucopia</title>
  <link rel="stylesheet" href="styles.css" />
</head>
<body>
  <header class="site-header">
    <div class="header-top">
      <p class="eyebrow">Newport Cornucopia</p>
      <div class="theme-toggle" role="group" aria-label="Lighting mode">
        <button class="theme-btn" type="button" data-theme="day" aria-pressed="true">Day</button>
        <button class="theme-btn" type="button" data-theme="dusk" aria-pressed="false">Dusk</button>
      </div>
    </div>
    <h1>Victoria Place</h1>
    <div class="street-history">
      <p>
        Victoria Place is a matched pair of Regency-era terraces in Newport, comprising twelve
        three-storey townhouses arranged across a North Side (Nos. 1–6) and a South Side (Nos. 7–12).
        Distinguished by their rusticated ground floors, Tuscan-columned porticos, and ornate
        first-floor wrought-iron balconies, the street preserves a remarkably intact architectural
        ensemble.
      </p>
      <p>
        Scroll horizontally along each terrace below to inspect the elevations and read the history
        of the households and occupants who lived behind each front door.
      </p>
    </div>
  </header>

  <main>
    <section class="terrace-section" aria-labelledby="north-heading">
      <div class="section-bar">
        <h2 id="north-heading">North Side (Nos. 1 – 6)</h2>
        <div class="scroll-controls">
          <span class="scroll-hint">Scroll horizontally &rarr;</span>
          <button class="scroll-btn" type="button" data-scroll-target="north-viewport" data-dir="-1" aria-label="Scroll North Side left">&larr;</button>
          <button class="scroll-btn" type="button" data-scroll-target="north-viewport" data-dir="1" aria-label="Scroll North Side right">&rarr;</button>
        </div>
      </div>
      <div class="scroll-viewport" id="north-viewport">
        <div class="terrace-track">
          <div class="elevation-wrap">
            {north_svg}
          </div>
          <div class="cards-row">
{make_cards([6, 5, 4, 3, 2, 1])}
          </div>
        </div>
      </div>
    </section>

    <section class="terrace-section" aria-labelledby="south-heading">
      <div class="section-bar">
        <h2 id="south-heading">South Side (Nos. 7 – 12)</h2>
        <div class="scroll-controls">
          <span class="scroll-hint">Scroll horizontally &rarr;</span>
          <button class="scroll-btn" type="button" data-scroll-target="south-viewport" data-dir="-1" aria-label="Scroll South Side left">&larr;</button>
          <button class="scroll-btn" type="button" data-scroll-target="south-viewport" data-dir="1" aria-label="Scroll South Side right">&rarr;</button>
        </div>
      </div>
      <div class="scroll-viewport" id="south-viewport">
        <div class="terrace-track">
          <div class="elevation-wrap">
            {south_svg}
          </div>
          <div class="cards-row">
{make_cards([12, 11, 10, 9, 8, 7])}
          </div>
        </div>
      </div>
    </section>
  </main>

  <dialog class="advert-dialog" id="advert-dialog">
    <div class="dialog-head">
      <h4 id="advert-dialog-title">Archive Advert</h4>
      <button class="dialog-close" type="button" id="advert-dialog-close">Close</button>
    </div>
    <img id="advert-dialog-img" src="" alt="" />
  </dialog>

  <footer class="site-footer">
    <p>Newport Cornucopia &middot; Architectural elevation &amp; street history scaffold for Victoria Place.</p>
  </footer>

  <script>
    const themeBtns = document.querySelectorAll('.theme-btn');
    function setTheme(mode) {{
      const isDusk = mode === 'dusk';
      document.body.classList.toggle('theme-dusk', isDusk);
      themeBtns.forEach((b) => {{
        b.setAttribute('aria-pressed', String(b.dataset.theme === mode));
      }});
    }}
    themeBtns.forEach((btn) => {{
      btn.addEventListener('click', () => setTheme(btn.dataset.theme));
    }});
    if (new URLSearchParams(window.location.search).get('theme') === 'dusk') setTheme('dusk');

    document.querySelectorAll('.scroll-btn').forEach((btn) => {{
      btn.addEventListener('click', () => {{
        const target = document.getElementById(btn.dataset.scrollTarget);
        const dir = Number(btn.dataset.dir);
        target.scrollBy({{ left: dir * 360, behavior: 'smooth' }});
      }});
    }});

    function setActiveHouse(houseNum, active) {{
      document.querySelectorAll(`[data-house="${{houseNum}}"]`).forEach((el) => {{
        el.classList.toggle('is-active', active);
      }});
    }}

    document.querySelectorAll('.house-group, .house-card').forEach((el) => {{
      const num = el.dataset.house;
      el.addEventListener('mouseenter', () => setActiveHouse(num, true));
      el.addEventListener('mouseleave', () => setActiveHouse(num, false));
      el.addEventListener('click', (e) => {{
        if (e.target.closest('.advert-btn')) return;
        const card = document.getElementById(`card-house-${{num}}`);
        if (card) card.scrollIntoView({{ behavior: 'smooth', inline: 'center', block: 'nearest' }});
      }});
    }});

    const dialog = document.getElementById('advert-dialog');
    const dialogImg = document.getElementById('advert-dialog-img');
    const dialogTitle = document.getElementById('advert-dialog-title');
    document.querySelectorAll('.advert-btn').forEach((btn) => {{
      btn.addEventListener('click', () => {{
        dialogImg.src = btn.dataset.advertSrc;
        dialogImg.alt = btn.dataset.advertTitle;
        dialogTitle.textContent = btn.dataset.advertTitle;
        dialog.showModal();
      }});
    }});
    document.getElementById('advert-dialog-close').addEventListener('click', () => dialog.close());
    dialog.addEventListener('click', (e) => {{
      if (e.target === dialog) dialog.close();
    }});
  </script>
</body>
</html>
"""

out_html = os.path.join(SITE_DIR, "index.html")
with open(out_html, "w", encoding="utf-8") as f:
    f.write(html)
print(f"Wrote {out_html} ({os.path.getsize(out_html):,} bytes)")
