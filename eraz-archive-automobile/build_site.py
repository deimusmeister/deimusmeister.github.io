#!/usr/bin/env python3
"""Static site generator for the trilingual (EN default, HY, RU) ErAZ Vehicle Archive."""

import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "data"))

from i18n_content import FAMILY_LABELS, HISTORY_PARAGRAPHS, UI_STRINGS
from vehicles_trilingual import VEHICLES

SOURCE = {
    "index_url": "https://max-models.ru/History/ErAZ",
    "history_url": "https://max-models.ru/ErAZ-Histori",
    "logo_url": "https://max-models.ru/data/1/eraz.gif",
}

VEHICLES_DIR = ROOT / "vehicles"
DEFAULT_LANG = "en"

SPOTLIGHT_SLUGS = [
    "raf-977k",
    "eraz-762",
    "eraz-762p",
    "eraz-3730",
    "eraz-37302",
    "eraz-3218",
    "eraz-3731",
    "eraz-bronik",
]


def esc(value: str) -> str:
    return html.escape(value or "", quote=True)


def ui(key: str) -> str:
    return UI_STRINGS[DEFAULT_LANG][key]


def build_search_blob(v: dict) -> str:
    parts = [v.get("year", "")]
    for lang in ("en", "hy", "ru"):
        parts.extend([v["name"][lang], v["index_label"][lang], v["role"][lang], FAMILY_LABELS[v["family"]][lang]])
    return " ".join(p for p in parts if p)


def render_header(active_nav: str, prefix: str) -> str:
    nav_items = [
        ("welcome", f"{prefix}index.html", "nav_welcome"),
        ("vehicles", f"{prefix}vehicles.html", "nav_vehicles"),
        ("history", f"{prefix}history.html", "nav_history"),
    ]
    links = "\n          ".join(
        f'<a class="nav-link{" active" if key == active_nav else ""}" href="{href}" data-i18n="{i18n_key}">{esc(ui(i18n_key))}</a>'
        for key, href, i18n_key in nav_items
    )
    return f"""  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="{prefix}index.html">
        <img class="brand-logo" src="{esc(SOURCE['logo_url'])}" alt="ErAZ Emblem" referrerpolicy="no-referrer">
        <span class="brand-text">
          <span class="brand-title" data-i18n="brand_title">{esc(ui('brand_title'))}</span>
          <span class="brand-sub" data-i18n="brand_sub">{esc(ui('brand_sub'))}</span>
        </span>
      </a>
      <div class="header-controls">
        <nav class="site-nav" aria-label="Primary navigation">
          {links}
        </nav>
        <div class="lang-switcher" role="group" aria-label="Language switcher">
          <button type="button" class="lang-btn active" data-lang-btn="en" aria-pressed="true">EN</button>
          <button type="button" class="lang-btn" data-lang-btn="hy" aria-pressed="false">ՀԱՅ</button>
          <button type="button" class="lang-btn" data-lang-btn="ru" aria-pressed="false">РУС</button>
        </div>
      </div>
    </div>
  </header>"""


def render_footer() -> str:
    return f"""  <footer class="site-footer">
    <div class="container footer-inner">
      <div data-i18n="footer_left">{esc(ui('footer_left'))}</div>
      <div>
        <span data-i18n="footer_source_prefix">{esc(ui('footer_source_prefix'))}</span>
        <a href="{esc(SOURCE['index_url'])}" target="_blank" rel="noopener noreferrer">max-models.ru/History/ErAZ</a>
        &middot;
        <a href="{esc(SOURCE['history_url'])}" target="_blank" rel="noopener noreferrer" data-i18n="footer_history_link">{esc(ui('footer_history_link'))}</a>
      </div>
    </div>
  </footer>"""


def render_page_shell(
    title: str,
    description: str,
    active_nav: str,
    prefix: str,
    page_type: str,
    body_html: str,
    vehicle_slug: str = "",
    extra_body: str = "",
) -> str:
    header = render_header(active_nav, prefix)
    footer = render_footer()
    slug_attr = f' data-vehicle-slug="{esc(vehicle_slug)}"' if vehicle_slug else ""
    return f"""<!DOCTYPE html>
<html lang="{DEFAULT_LANG}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="stylesheet" href="{prefix}assets/styles.css">
</head>
<body data-page-type="{esc(page_type)}"{slug_attr}>
{header}
  <main class="container">
{body_html}
  </main>
{footer}
{extra_body}
  <script src="{prefix}assets/i18n.js"></script>
  <script src="{prefix}assets/app.js"></script>
</body>
</html>
"""


def render_vehicle_card(v: dict) -> str:
    images = v.get("images", [])
    order_str = f"#{v['order']:02d}"
    href = f"vehicles/{v['slug']}.html"
    name_en = v["name"][DEFAULT_LANG]
    role_en = v["role"][DEFAULT_LANG]
    fam_en = FAMILY_LABELS[v["family"]][DEFAULT_LANG]

    if images:
        word = ui("photo_singular") if len(images) == 1 else ui("photo_plural")
        media_html = (
            f'<img src="{esc(images[0]["url"])}" alt="{esc(name_en)}" '
            f'loading="lazy" referrerpolicy="no-referrer">'
            f'<span class="card-photo-count" data-v-photo-count="{len(images)}">{len(images)} {esc(word)}</span>'
        )
    else:
        media_html = '<div class="card-no-photo" data-v-no-photo>NO PHOTO IN SOURCE<br>max-models.ru</div>'

    year_tag = f'<span class="tag tag-accent">{esc(v["year"])}</span>' if v.get("year") else ""
    has_desc = bool(v["description"][DEFAULT_LANG])
    desc_tag = (
        f'<span class="tag tag-blue" data-v-detailed-specs>{esc(ui("tag_detailed_specs"))}</span>'
        if has_desc
        else ""
    )

    return f"""      <article class="vehicle-card" data-vehicle-card data-vehicle-slug-item="{esc(v['slug'])}" data-family="{esc(v['family'])}" data-has-photos="{'true' if images else 'false'}" data-search="{esc(build_search_blob(v))}">
        <a class="card-media" href="{href}">
          {media_html}
          <span class="card-order">{order_str}</span>
        </a>
        <div class="card-body">
          <h3 class="card-title"><a href="{href}" data-v-name>{esc(name_en)}</a></h3>
          <div class="card-role" data-v-role>{esc(role_en)}</div>
          <div class="card-tags">
            {year_tag}
            <span class="tag" data-v-family>{esc(fam_en)}</span>
            {desc_tag}
          </div>
        </div>
      </article>"""


def build_welcome_page() -> str:
    total_vehicles = len(VEHICLES)
    with_subpages = sum(1 for v in VEHICLES if v.get("source_url"))
    total_photos = sum(len(v.get("images", [])) for v in VEHICLES)

    fam_762 = sum(1 for v in VEHICLES if v["family"] == "762")
    fam_3730 = sum(1 for v in VEHICLES if v["family"] == "3730")
    fam_special = sum(1 for v in VEHICLES if v["family"] == "special")

    by_slug = {v["slug"]: v for v in VEHICLES}
    spotlight_cards = "\n".join(
        render_vehicle_card(by_slug[s]) for s in SPOTLIGHT_SLUGS if s in by_slug
    )

    quick_rows = "\n".join(
        f"""          <tr data-vehicle-slug-item="{esc(v['slug'])}">
            <td class="mono">#{v['order']:02d}</td>
            <td><a href="vehicles/{v['slug']}.html"><strong data-v-name>{esc(v['name'][DEFAULT_LANG])}</strong></a></td>
            <td data-v-role>{esc(v['role'][DEFAULT_LANG])}</td>
            <td class="mono">{esc(v['year'] or '—')}</td>
            <td class="mono">{len(v.get('images', []))}</td>
            <td><a href="vehicles/{v['slug']}.html" data-v-action="open_page">{esc(ui('open_page'))}</a></td>
          </tr>"""
        for v in VEHICLES
    )

    body = f"""    <section class="hero">
      <div>
        <span class="eyebrow" data-i18n="hero_eyebrow">{esc(ui('hero_eyebrow'))}</span>
        <h1 data-i18n="hero_h1">{esc(ui('hero_h1'))}</h1>
        <p data-i18n="hero_p">{esc(ui('hero_p'))}</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="vehicles.html" data-i18n="hero_cta_vehicles">{esc(ui('hero_cta_vehicles'))}</a>
          <a class="btn btn-secondary" href="history.html" data-i18n="hero_cta_history">{esc(ui('hero_cta_history'))}</a>
        </div>
      </div>
      <div class="hero-emblem-card">
        <img src="{esc(SOURCE['logo_url'])}" alt="Emblem of Yerevan Automotive Plant (ErAZ)" referrerpolicy="no-referrer">
        <div class="hero-emblem-caption">
          <strong data-i18n="emblem_title">{esc(ui('emblem_title'))}</strong><br>
          <span data-i18n="emblem_sub">{esc(ui('emblem_sub'))}</span>
        </div>
      </div>
    </section>

    <section class="stats-grid" aria-label="Archive summary metrics">
      <div class="stat-card">
        <div class="stat-value">{total_vehicles}</div>
        <div class="stat-label" data-i18n="stat_pages">{esc(ui('stat_pages'))}</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{with_subpages}</div>
        <div class="stat-label" data-i18n="stat_subpages">{esc(ui('stat_subpages'))}</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{total_photos}</div>
        <div class="stat-label" data-i18n="stat_photos">{esc(ui('stat_photos'))}</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">1964</div>
        <div class="stat-label" data-i18n="stat_founded">{esc(ui('stat_founded'))}</div>
      </div>
    </section>

    <section>
      <div class="section-header">
        <h2 data-i18n="sec_families">{esc(ui('sec_families'))}</h2>
        <a href="vehicles.html" data-i18n="sec_families_link">{esc(ui('sec_families_link'))}</a>
      </div>
      <div class="family-grid">
        <a class="family-card" href="vehicles.html?family=762">
          <div>
            <h3 data-i18n="fam_762_title">{esc(ui('fam_762_title'))}</h3>
            <p data-i18n="fam_762_desc">{esc(ui('fam_762_desc'))}</p>
          </div>
          <div class="family-meta">
            <span data-family-count="{fam_762}">{fam_762} {esc(ui('vehicles_count_word'))}</span>
            <span data-i18n="view_series">{esc(ui('view_series'))}</span>
          </div>
        </a>
        <a class="family-card" href="vehicles.html?family=3730">
          <div>
            <h3 data-i18n="fam_3730_title">{esc(ui('fam_3730_title'))}</h3>
            <p data-i18n="fam_3730_desc">{esc(ui('fam_3730_desc'))}</p>
          </div>
          <div class="family-meta">
            <span data-family-count="{fam_3730}">{fam_3730} {esc(ui('vehicles_count_word'))}</span>
            <span data-i18n="view_series">{esc(ui('view_series'))}</span>
          </div>
        </a>
        <a class="family-card" href="vehicles.html?family=special">
          <div>
            <h3 data-i18n="fam_special_title">{esc(ui('fam_special_title'))}</h3>
            <p data-i18n="fam_special_desc">{esc(ui('fam_special_desc'))}</p>
          </div>
          <div class="family-meta">
            <span data-family-count="{fam_special}">{fam_special} {esc(ui('vehicles_count_word'))}</span>
            <span data-i18n="view_series">{esc(ui('view_series'))}</span>
          </div>
        </a>
      </div>
    </section>

    <section>
      <div class="section-header">
        <h2 data-i18n="sec_featured">{esc(ui('sec_featured'))}</h2>
        <a href="vehicles.html?photos=1" data-i18n="sec_featured_link">{esc(ui('sec_featured_link'))}</a>
      </div>
      <div class="vehicle-grid">
{spotlight_cards}
      </div>
    </section>

    <section>
      <div class="section-header">
        <h2 data-i18n="sec_index">{esc(ui('sec_index'))}</h2>
        <a href="vehicles.html" data-i18n="sec_index_link">{esc(ui('sec_index_link'))}</a>
      </div>
      <div class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th data-i18n="th_num">{esc(ui('th_num'))}</th>
              <th data-i18n="th_model">{esc(ui('th_model'))}</th>
              <th data-i18n="th_type">{esc(ui('th_type'))}</th>
              <th data-i18n="th_year">{esc(ui('th_year'))}</th>
              <th data-i18n="th_photos">{esc(ui('th_photos'))}</th>
              <th data-i18n="th_page">{esc(ui('th_page'))}</th>
            </tr>
          </thead>
          <tbody>
{quick_rows}
          </tbody>
        </table>
      </div>
    </section>"""

    return render_page_shell(
        title=ui("title_welcome"),
        description="Welcome page and structured index of all 42 ErAZ vehicles in English, Armenian, and Russian.",
        active_nav="welcome",
        prefix="",
        page_type="welcome",
        body_html=body,
    )


def build_vehicles_page() -> str:
    cards_html = "\n".join(render_vehicle_card(v) for v in VEHICLES)

    table_rows = []
    for v in VEHICLES:
        images = v.get("images", [])
        href = f"vehicles/{v['slug']}.html"
        name_en = v["name"][DEFAULT_LANG]
        thumb = (
            f'<img class="table-thumb" src="{esc(images[0]["url"])}" alt="{esc(name_en)}" loading="lazy" referrerpolicy="no-referrer">'
            if images
            else '<span class="mono" style="font-size:0.75rem;color:var(--ink-muted);">—</span>'
        )
        table_rows.append(
            f"""          <tr data-vehicle-row data-vehicle-slug-item="{esc(v['slug'])}" data-family="{esc(v['family'])}" data-has-photos="{'true' if images else 'false'}" data-search="{esc(build_search_blob(v))}">
            <td class="mono">#{v['order']:02d}</td>
            <td><a href="{href}">{thumb}</a></td>
            <td>
              <a href="{href}"><strong data-v-name>{esc(name_en)}</strong></a><br>
              <small style="color:var(--ink-muted);" data-v-index-label>{esc(v['index_label'][DEFAULT_LANG])}</small>
            </td>
            <td data-v-role>{esc(v['role'][DEFAULT_LANG])}</td>
            <td class="mono">{esc(v['year'] or '—')}</td>
            <td data-v-family>{esc(FAMILY_LABELS[v['family']][DEFAULT_LANG])}</td>
            <td class="mono">{len(images)}</td>
            <td><a href="{href}" data-v-action="details_link">{esc(ui('details_link'))}</a></td>
          </tr>"""
        )

    body = f"""    <div class="breadcrumb">
      <a href="index.html" data-i18n="nav_welcome">{esc(ui('nav_welcome'))}</a> &rsaquo; <span data-i18n="nav_vehicles">{esc(ui('nav_vehicles'))}</span>
    </div>

    <div class="section-header" style="margin-top:0;">
      <h1><span data-i18n="dir_title_prefix">{esc(ui('dir_title_prefix'))}</span> (<span id="visible-count">{len(VEHICLES)}</span> / {len(VEHICLES)})</h1>
      <a href="{esc(SOURCE['index_url'])}" target="_blank" rel="noopener noreferrer" data-i18n="source_index_link">{esc(ui('source_index_link'))}</a>
    </div>

    <div class="controls-bar">
      <div class="filter-group" role="group" aria-label="Filter by family">
        <button type="button" class="filter-btn active" data-family-filter="all" data-i18n="filter_all">{esc(ui('filter_all'))}</button>
        <button type="button" class="filter-btn" data-family-filter="762" data-i18n="filter_762">{esc(ui('filter_762'))}</button>
        <button type="button" class="filter-btn" data-family-filter="3730" data-i18n="filter_3730">{esc(ui('filter_3730'))}</button>
        <button type="button" class="filter-btn" data-family-filter="special" data-i18n="filter_special">{esc(ui('filter_special'))}</button>
      </div>

      <div class="filter-group">
        <input id="vehicle-search" class="search-input" type="search" placeholder="{esc(ui('search_placeholder'))}" data-i18n-placeholder="search_placeholder" aria-label="Search vehicles">
        <label style="display:flex;align-items:center;gap:0.35rem;font-size:0.86rem;cursor:pointer;">
          <input id="filter-photos-only" type="checkbox"> <span data-i18n="photos_only">{esc(ui('photos_only'))}</span>
        </label>
        <button type="button" class="filter-btn active" data-view-mode="grid" data-i18n="view_grid">{esc(ui('view_grid'))}</button>
        <button type="button" class="filter-btn" data-view-mode="table" data-i18n="view_table">{esc(ui('view_table'))}</button>
      </div>
    </div>

    <div id="vehicles-grid-view" class="vehicle-grid">
{cards_html}
    </div>

    <div id="vehicles-table-view" class="table-wrap hidden">
      <table class="data-table">
        <thead>
          <tr>
            <th data-i18n="th_num">{esc(ui('th_num'))}</th>
            <th data-i18n="th_photo">{esc(ui('th_photo'))}</th>
            <th data-i18n="th_model_catalog">{esc(ui('th_model_catalog'))}</th>
            <th data-i18n="th_type">{esc(ui('th_type'))}</th>
            <th data-i18n="th_year">{esc(ui('th_year'))}</th>
            <th data-i18n="th_series">{esc(ui('th_series'))}</th>
            <th data-i18n="th_photos">{esc(ui('th_photos'))}</th>
            <th data-i18n="th_page">{esc(ui('th_page'))}</th>
          </tr>
        </thead>
        <tbody id="vehicles-table-body">
{"".join(table_rows)}
        </tbody>
      </table>
    </div>

    <div id="directory-empty" class="empty-gallery hidden" data-i18n="dir_empty">
      {esc(ui('dir_empty'))}
    </div>"""

    return render_page_shell(
        title=ui("title_vehicles"),
        description="Filterable directory and list of all 42 ErAZ vehicles and modifications in English, Armenian, and Russian.",
        active_nav="vehicles",
        prefix="",
        page_type="vehicles",
        body_html=body,
    )


def build_history_page() -> str:
    timeline_items = "\n".join(
        f"""      <div class="timeline-item">
        <p data-history-idx="{i}">{esc(para)}</p>
      </div>"""
        for i, para in enumerate(HISTORY_PARAGRAPHS[DEFAULT_LANG])
    )

    body = f"""    <div class="breadcrumb">
      <a href="index.html" data-i18n="nav_welcome">{esc(ui('nav_welcome'))}</a> &rsaquo; <span data-i18n="nav_history">{esc(ui('nav_history'))}</span>
    </div>

    <section class="detail-panel">
      <div class="detail-header">
        <span class="eyebrow" data-i18n="history_eyebrow">{esc(ui('history_eyebrow'))}</span>
        <h1 data-i18n="history_h1">{esc(ui('history_h1'))}</h1>
        <p class="detail-subtitle">
          <span data-i18n="history_sub_prefix">{esc(ui('history_sub_prefix'))}</span>
          <a href="{esc(SOURCE['history_url'])}" target="_blank" rel="noopener noreferrer">max-models.ru/ErAZ-Histori</a>.
        </p>
      </div>

      <div class="timeline">
{timeline_items}
      </div>

      <div class="pager">
        <a class="btn btn-secondary" href="index.html" data-i18n="back_welcome">{esc(ui('back_welcome'))}</a>
        <a class="btn btn-primary" href="vehicles.html" data-i18n="explore_42">{esc(ui('explore_42'))}</a>
      </div>
    </section>"""

    return render_page_shell(
        title=ui("title_history"),
        description="Historical chronicle of the Yerevan Automotive Plant (ErAZ) from 1964 to 1995 in English, Armenian, and Russian.",
        active_nav="history",
        prefix="",
        page_type="history",
        body_html=body,
    )


def build_vehicle_page(v: dict, idx: int) -> str:
    images = v.get("images", [])
    prev_v = VEHICLES[idx - 1] if idx > 0 else None
    next_v = VEHICLES[idx + 1] if idx + 1 < len(VEHICLES) else None
    fam_en = FAMILY_LABELS[v["family"]][DEFAULT_LANG]

    if images:
        first = images[0]
        thumbs_html = "\n".join(
            f"""          <button type="button" class="thumb-btn{' active' if i == 0 else ''}" data-gallery-idx="{i}" data-url="{esc(img['url'])}" data-caption="{esc(img['caption'][DEFAULT_LANG])}" aria-label="View photo {i + 1}">
            <img src="{esc(img['url'])}" alt="{esc(img['caption'][DEFAULT_LANG])}" loading="lazy" referrerpolicy="no-referrer">
          </button>"""
            for i, img in enumerate(images)
        )
        gallery_html = f"""      <section aria-label="Photo gallery">
        <div class="gallery-main" id="gallery-main-trigger" title="{esc(ui('gallery_zoom_hint'))}">
          <img id="gallery-main-img" src="{esc(first['url'])}" alt="{esc(first['caption'][DEFAULT_LANG])}" referrerpolicy="no-referrer">
          <div class="gallery-caption">
            <span id="gallery-caption-text">{esc(first['caption'][DEFAULT_LANG])}</span>
            <span class="mono" id="gallery-counter">1 / {len(images)}</span>
          </div>
        </div>
        <div class="gallery-thumbs">
{thumbs_html}
        </div>
      </section>"""
    else:
        gallery_html = f"""      <section aria-label="Photo gallery">
        <div class="empty-gallery">
          <strong data-i18n="empty_gallery_title">{esc(ui('empty_gallery_title'))}</strong><br>
          <span data-i18n="empty_gallery_desc">{esc(ui('empty_gallery_desc'))}</span>
        </div>
      </section>"""

    spec_rows = [
        f"""          <tr>
            <th data-i18n="spec_catalog_entry">{esc(ui('spec_catalog_entry'))}</th>
            <td id="spec-val-catalog">{esc(v['index_label'][DEFAULT_LANG])}</td>
          </tr>""",
        f"""          <tr>
            <th data-i18n="spec_family">{esc(ui('spec_family'))}</th>
            <td id="spec-val-family">{esc(fam_en)}</td>
          </tr>""",
    ]
    for i, spec in enumerate(v.get("specs", [])):
        spec_rows.append(
            f"""          <tr>
            <th id="spec-label-{i}">{esc(spec['label'][DEFAULT_LANG])}</th>
            <td id="spec-val-{i}">{esc(spec['value'][DEFAULT_LANG])}</td>
          </tr>"""
        )

    source_cell = (
        f'<a href="{esc(v["source_url"])}" target="_blank" rel="noopener noreferrer">{esc(v["source_url"])} &nearr;</a>'
        if v.get("source_url")
        else f'<a id="spec-source-no-subpage" href="{esc(SOURCE["index_url"])}" target="_blank" rel="noopener noreferrer">{esc(ui("spec_source_no_subpage"))}</a>'
    )
    spec_rows.append(
        f"""          <tr>
            <th data-i18n="spec_source_page">{esc(ui('spec_source_page'))}</th>
            <td>{source_cell}</td>
          </tr>"""
    )

    desc_html = ""
    if v["description"][DEFAULT_LANG]:
        paras = "\n".join(
            f"        <p>{esc(p)}</p>"
            for p in v["description"][DEFAULT_LANG].split("\n\n")
            if p.strip()
        )
        desc_html += f"""      <div class="prose-block">
        <h3 data-i18n="desc_heading">{esc(ui('desc_heading'))}</h3>
        <div id="detail-description-paras">
{paras}
        </div>
      </div>"""

    if v["factory_note"][DEFAULT_LANG]:
        desc_html += f"""      <div class="prose-block">
        <h3 data-i18n="factory_note_heading">{esc(ui('factory_note_heading'))}</h3>
        <p id="detail-factory-note">{esc(v['factory_note'][DEFAULT_LANG])}</p>
      </div>"""

    if not v["description"][DEFAULT_LANG]:
        note_key = "archival_note_with_photos" if images else "archival_note_no_photos"
        desc_html += f"""      <div class="note-box">
        <strong data-i18n="archival_note_label">{esc(ui('archival_note_label'))}</strong>
        <span data-i18n="{note_key}">{esc(ui(note_key))}</span>
      </div>"""

    sidebar_links = "\n".join(
        f"""        <li>
          <a href="{other['slug']}.html" class="{'active' if other['slug'] == v['slug'] else ''}">
            <span class="mono">#{other['order']:02d}</span>
            <span data-sidebar-slug="{esc(other['slug'])}">{esc(other['name'][DEFAULT_LANG])}</span>
          </a>
        </li>"""
        for other in VEHICLES
    )

    prev_btn = (
        f'<a id="pager-prev" class="btn btn-secondary" href="{prev_v["slug"]}.html">&larr; #{prev_v["order"]:02d} {esc(prev_v["name"][DEFAULT_LANG])}</a>'
        if prev_v
        else f'<a id="pager-prev" class="btn btn-secondary" href="../vehicles.html">{esc(ui("all_vehicles_btn"))}</a>'
    )
    next_btn = (
        f'<a id="pager-next" class="btn btn-primary" href="{next_v["slug"]}.html">#{next_v["order"]:02d} {esc(next_v["name"][DEFAULT_LANG])} &rarr;</a>'
        if next_v
        else f'<a id="pager-next" class="btn btn-primary" href="../vehicles.html">{esc(ui("back_directory_btn"))}</a>'
    )

    lightbox_html = f"""  <div id="lightbox" class="lightbox" aria-hidden="true" role="dialog" aria-label="Enlarged vehicle photograph">
    <div class="lightbox-inner">
      <img id="lightbox-img" src="" alt="" referrerpolicy="no-referrer">
      <div class="lightbox-bar">
        <button type="button" class="lightbox-btn" id="lightbox-prev" data-i18n="lb_prev">{esc(ui('lb_prev'))}</button>
        <span id="lightbox-caption"></span>
        <div style="display:flex;gap:0.5rem;">
          <button type="button" class="lightbox-btn" id="lightbox-next" data-i18n="lb_next">{esc(ui('lb_next'))}</button>
          <button type="button" class="lightbox-btn" id="lightbox-close" data-i18n="lb_close">{esc(ui('lb_close'))}</button>
        </div>
      </div>
    </div>
  </div>"""

    subtitle_text = (
        f"{v['role'][DEFAULT_LANG]} ({v['year']})"
        if v.get("year")
        else v["role"][DEFAULT_LANG]
    )

    body = f"""    <div class="breadcrumb">
      <a href="../index.html" data-i18n="nav_welcome">{esc(ui('nav_welcome'))}</a> &rsaquo;
      <a href="../vehicles.html" data-i18n="nav_vehicles">{esc(ui('nav_vehicles'))}</a> &rsaquo;
      <span id="bc-vehicle-name">#{v['order']:02d} {esc(v['name'][DEFAULT_LANG])}</span>
    </div>

    <div class="detail-layout">
      <article class="detail-panel">
        <header class="detail-header">
          <span id="detail-eyebrow" class="eyebrow">Model #{v['order']:02d} of {len(VEHICLES)} &bull; {esc(fam_en)}</span>
          <h1 id="detail-heading">{esc(v['page_heading'][DEFAULT_LANG] or v['name'][DEFAULT_LANG])}</h1>
          <p id="detail-subtitle" class="detail-subtitle">{esc(subtitle_text)}</p>
        </header>

{gallery_html}

        <section class="spec-section">
          <h2 data-i18n="spec_heading">{esc(ui('spec_heading'))}</h2>
          <table class="spec-table">
            <tbody>
{"".join(spec_rows)}
            </tbody>
          </table>

{desc_html}
        </section>

        <nav class="pager" aria-label="Vehicle pagination">
          {prev_btn}
          {next_btn}
        </nav>
      </article>

      <aside class="sidebar-card" aria-label="All ErAZ vehicle pages">
        <h3 data-i18n="sidebar_heading">{esc(ui('sidebar_heading'))}</h3>
        <ul class="sidebar-list">
{sidebar_links}
        </ul>
      </aside>
    </div>"""

    return render_page_shell(
        title=f"{v['name'][DEFAULT_LANG]} — {ui('title_vehicle_suffix')}",
        description=f"{v['name'][DEFAULT_LANG]} ({v['role'][DEFAULT_LANG]}): photos and technical details from max-models.ru/History/ErAZ.",
        active_nav="vehicles",
        prefix="../",
        page_type="vehicle",
        vehicle_slug=v["slug"],
        body_html=body,
        extra_body=lightbox_html if images else "",
    )


def main() -> None:
    VEHICLES_DIR.mkdir(parents=True, exist_ok=True)

    i18n_bundle = {
        "ui": UI_STRINGS,
        "families": FAMILY_LABELS,
        "history": HISTORY_PARAGRAPHS,
        "vehicles": VEHICLES,
    }
    (ROOT / "data" / "vehicles.json").write_text(
        json.dumps({"source": SOURCE, **i18n_bundle}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (ROOT / "assets" / "i18n.js").write_text(
        f"window.ERAZ_I18N = {json.dumps(i18n_bundle, ensure_ascii=False)};\n",
        encoding="utf-8",
    )

    (ROOT / "index.html").write_text(build_welcome_page(), encoding="utf-8")
    (ROOT / "vehicles.html").write_text(build_vehicles_page(), encoding="utf-8")
    (ROOT / "history.html").write_text(build_history_page(), encoding="utf-8")

    for idx, v in enumerate(VEHICLES):
        (VEHICLES_DIR / f"{v['slug']}.html").write_text(
            build_vehicle_page(v, idx),
            encoding="utf-8",
        )

    print(f"Generated trilingual assets/i18n.js, 3 root pages, and {len(VEHICLES)} vehicle pages in {ROOT}")


if __name__ == "__main__":
    main()
