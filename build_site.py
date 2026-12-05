import argparse
import html as html_lib
import json
import os

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(WORK_DIR, "output")
SITE_DIR = os.path.join(WORK_DIR, "site")
DATA_JSON = os.path.join(SITE_DIR, "data", "houses.json")
STORIES_JSON = os.path.join(SITE_DIR, "data", "stories.json")
os.makedirs(SITE_DIR, exist_ok=True)

with open(os.path.join(OUT_DIR, "victoria_place_north_elevation.svg"), encoding="utf-8") as f:
    north_svg = f.read()

with open(os.path.join(OUT_DIR, "victoria_place_south_elevation.svg"), encoding="utf-8") as f:
    south_svg = f.read()


def render_advert_btn(n, adv):
    adv_src = html_lib.escape(adv["src"])
    adv_cap = html_lib.escape(adv["caption"])
    return f"""
                <button class="advert-btn" type="button" data-advert-src="{adv_src}" data-advert-title="No. {n} Victoria Place — {adv_cap}">
                  <img src="{adv_src}" alt="{adv_cap}" decoding="async" />
                  <span class="advert-caption"><span>{adv_cap}</span><span>Click to enlarge &nearr;</span></span>
                </button>"""


def render_card(n, house_data, stories_data):
    data = house_data.get(str(n))
    story_entry = stories_data.get(str(n))
    has_stories = bool(story_entry and story_entry.get("stories"))

    if data and data.get("occupants"):
        subtitle = html_lib.escape(
            story_entry["headline"]
            if has_stories and story_entry.get("headline")
            else data.get("subtitle", "Occupant Chronicle")
        )
        rows = []
        occs = data["occupants"]
        for occ in occs:
            advert_html = render_advert_btn(n, occ["advert"]) if "advert" in occ else ""
            note_html = (
                f'\n                <p class="chronicle-note">{html_lib.escape(occ["note"])}</p>'
                if occ.get("note")
                else ""
            )
            rows.append(f"""              <li class="chronicle-item">
                <span class="chronicle-era">{html_lib.escape(occ["era"])}</span>
                <span class="chronicle-name">{html_lib.escape(occ["name"])}</span>
                <span class="chronicle-role">{html_lib.escape(occ["role"])}</span>{note_html}{advert_html}
              </li>""")
        chronicle_html = "\n".join(rows)
        dir_count = len(occs)
    else:
        subtitle = "Occupant Chronicle"
        chronicle_html = f"""              <li class="chronicle-item">
                <span class="chronicle-era">c. 1851</span>
                <span class="chronicle-name">[First Occupant Name]</span>
                <span class="chronicle-role">[Trade or Profession]</span>
                <p class="chronicle-note">Add census details, trade directory entries, or an advert clipping for No. {n}.</p>
              </li>"""
        dir_count = 1

    if has_stories:
        story_blocks = []
        for st in story_entry["stories"]:
            adverts_html = "".join(render_advert_btn(n, adv) for adv in st.get("adverts", []))
            era_html = f'<span class="chronicle-era">{html_lib.escape(st["era"])}</span>' if st.get("era") else ""
            raw_body = st.get("body", "")
            paragraphs = raw_body if isinstance(raw_body, list) else [p for p in str(raw_body).split("\n\n") if p.strip()]
            body_html = "".join(f'\n                <p class="story-body">{html_lib.escape(p)}</p>' for p in paragraphs)
            story_blocks.append(f"""              <div class="story-block">
                {era_html}
                <h4 class="story-title">{html_lib.escape(st["title"])}</h4>{body_html}{adverts_html}
              </div>""")
        stories_panel = "\n".join(story_blocks)
        tabs_html = f"""
            <div class="card-tabs" role="tablist" aria-label="No. {n} sections">
              <button class="card-tab" type="button" role="tab" aria-selected="true" data-tab-target="stories-{n}">Stories &amp; Adverts</button>
              <button class="card-tab" type="button" role="tab" aria-selected="false" data-tab-target="dir-{n}">Directory ({dir_count})</button>
            </div>
            <div class="tab-panel chronicle-scroll" id="stories-{n}" role="tabpanel">
{stories_panel}
            </div>
            <div class="tab-panel chronicle-scroll" id="dir-{n}" role="tabpanel" hidden>
              <ol class="chronicle">
{chronicle_html}
              </ol>
            </div>"""
    else:
        tabs_html = f"""
            <div class="chronicle-scroll">
              <ol class="chronicle">
{chronicle_html}
              </ol>
            </div>"""

    return f"""          <article class="house-card" data-house="{n}" id="card-house-{n}">
            <span class="house-number">No. {n} Victoria Place</span>
            <h3>{subtitle}</h3>{tabs_html}
          </article>"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--placeholder", action="store_true", help="Build with placeholder cards instead of houses.json")
    args = parser.parse_args()

    house_data = {}
    if not args.placeholder and os.path.exists(DATA_JSON):
        with open(DATA_JSON, encoding="utf-8") as f:
            house_data = json.load(f)

    stories_data = {}
    if not args.placeholder and os.path.exists(STORIES_JSON):
        with open(STORIES_JSON, encoding="utf-8") as f:
            stories_data = json.load(f)

    def make_cards(house_nums):
        return "\n".join(render_card(n, house_data, stories_data) for n in house_nums)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Victoria Place — Newport Cornucopia</title>
  <link rel="stylesheet" href="styles.css" />
</head>
<body class="theme-dusk">
  <header class="site-header">
    <p class="eyebrow">Newport Cornucopia</p>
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
        if (e.target.closest('.advert-btn, .card-tab')) return;
        const card = document.getElementById(`card-house-${{num}}`);
        if (card) card.scrollIntoView({{ behavior: 'smooth', inline: 'center', block: 'nearest' }});
      }});
    }});

    document.querySelectorAll('.card-tab').forEach((tab) => {{
      tab.addEventListener('click', () => {{
        const card = tab.closest('.house-card');
        card.querySelectorAll('.card-tab').forEach((t) => t.setAttribute('aria-selected', String(t === tab)));
        card.querySelectorAll('.tab-panel').forEach((p) => {{
          p.hidden = p.id !== tab.dataset.tabTarget;
        }});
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
