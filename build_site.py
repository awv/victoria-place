import argparse
import html as html_lib
import json
import os

WORK_DIR = "/Users/robgale/.gemini/antigravity/scratch/victoria-place-stitch"
OUT_DIR = os.path.join(WORK_DIR, "output")
SITE_DIR = os.path.join(WORK_DIR, "site")
DATA_JSON = os.path.join(SITE_DIR, "data", "houses.json")
os.makedirs(SITE_DIR, exist_ok=True)

with open(os.path.join(OUT_DIR, "victoria_place_north_elevation.svg"), encoding="utf-8") as f:
    north_svg = f.read()

with open(os.path.join(OUT_DIR, "victoria_place_south_elevation.svg"), encoding="utf-8") as f:
    south_svg = f.read()


def render_card(n, house_data, initial_visible=4):
    data = house_data.get(str(n))
    if data and data.get("occupants"):
        subtitle = html_lib.escape(data.get("subtitle", "Occupant Chronicle"))
        rows = []
        occs = data["occupants"]
        for idx, occ in enumerate(occs):
            hidden_cls = " is-hidden" if idx >= initial_visible else ""
            advert_html = ""
            if "advert" in occ:
                adv_src = html_lib.escape(occ["advert"]["src"])
                adv_cap = html_lib.escape(occ["advert"]["caption"])
                advert_html = f"""
                <button class="advert-btn" type="button" data-advert-src="{adv_src}" data-advert-title="No. {n} Victoria Place — {adv_cap}">
                  <img src="{adv_src}" alt="{adv_cap}" decoding="async" />
                  <span class="advert-caption"><span>{adv_cap}</span><span>Click to enlarge &nearr;</span></span>
                </button>"""
            note_html = (
                f'\n                <p class="chronicle-note">{html_lib.escape(occ["note"])}</p>'
                if occ.get("note")
                else ""
            )
            rows.append(f"""              <li class="chronicle-item{hidden_cls}">
                <span class="chronicle-era">{html_lib.escape(occ["era"])}</span>
                <span class="chronicle-name">{html_lib.escape(occ["name"])}</span>
                <span class="chronicle-role">{html_lib.escape(occ["role"])}</span>{note_html}{advert_html}
              </li>""")
        chronicle_html = "\n".join(rows)
        extra_count = len(occs) - initial_visible
        toggle_html = (
            f'\n            <button class="chronicle-toggle" type="button" data-card="card-house-{n}" data-extra="{extra_count}">Show all {len(occs)} entries (+{extra_count} more)</button>'
            if extra_count > 0
            else ""
        )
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
        toggle_html = ""

    return f"""          <article class="house-card" data-house="{n}" id="card-house-{n}">
            <span class="house-number">No. {n} Victoria Place</span>
            <h3>{subtitle}</h3>
            <ol class="chronicle">
{chronicle_html}
            </ol>{toggle_html}
          </article>"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--placeholder", action="store_true", help="Build with placeholder cards instead of houses.json")
    args = parser.parse_args()

    house_data = {}
    if not args.placeholder and os.path.exists(DATA_JSON):
        with open(DATA_JSON, encoding="utf-8") as f:
            house_data = json.load(f)

    def make_cards(house_nums):
        return "\n".join(render_card(n, house_data) for n in house_nums)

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
        Built in 1844 by Rennie Logan&mdash;the engineering contractors behind Newport&rsquo;s Town
        Dock&mdash;on land provided by William Townshend to form a new route off Stow Hill,
        Victoria Place is one of the city&rsquo;s finest surviving early-Victorian urban ensembles.
        Arranged as a matched pair of three-storey stuccoed terraces across a North Side (Nos. 1&ndash;6)
        and South Side (Nos. 7&ndash;12), the houses are distinguished by their channelled ground
        floors, Ionic-columned doorcases, bracketed first-floor window hoods, and ornate iron
        balconies&mdash;features that earned the terraces Grade II listed protection from Cadw.
      </p>
      <p>
        In its heyday, Victoria Place stood at the heart of Newport&rsquo;s commercial and
        professional life, housing shipowners, corn and timber merchants, railway and customs
        officials, physicians, and private schools&mdash;alongside basement kitchens and domestic
        staff below stairs. Like many grand town terraces, the street experienced subdivision and
        decline in the mid-twentieth century before thorough public and private restoration
        returned the houses to their original character. Scroll horizontally along each terrace
        below to explore the buildings and trace the generations of residents recorded in
        Newport&rsquo;s street directories from 1848 onward.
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
        if (e.target.closest('.advert-btn, .chronicle-toggle')) return;
        const card = document.getElementById(`card-house-${{num}}`);
        if (card) card.scrollIntoView({{ behavior: 'smooth', inline: 'center', block: 'nearest' }});
      }});
    }});

    document.querySelectorAll('.chronicle-toggle').forEach((btn) => {{
      btn.addEventListener('click', () => {{
        const card = document.getElementById(btn.dataset.card);
        const expanded = btn.dataset.expanded === 'true';
        card.querySelectorAll('.chronicle-item').forEach((item, idx) => {{
          if (idx >= 4) item.classList.toggle('is-hidden', expanded);
        }});
        btn.dataset.expanded = String(!expanded);
        btn.textContent = expanded
          ? `Show all ${{card.querySelectorAll('.chronicle-item').length}} entries (+${{btn.dataset.extra}} more)`
          : 'Show fewer entries';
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


if __name__ == "__main__":
    main()
