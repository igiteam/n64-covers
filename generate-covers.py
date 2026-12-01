#!/usr/bin/env python3
"""
n64_games_js Games Grid Generator
Creates an Xemu-style grid website from your n64_games_js games JSON
Shows title as text overlay when image fails to load
Uses cartridge code for image filenames
"""

import json
import os
import re

# Configuration
JSON_FILE = "n64games.json"
OUTPUT_HTML = "index.html"
PLACEHOLDER_IMAGE = "https://raw.githubusercontent.com/igiteam/n64-covers/refs/heads/master/n64-cover-default.png"
RAW_BASE_URL = "https://raw.githubusercontent.com/igiteam/n64-covers/refs/heads/main/covers"
LABELS_FOLDER = "covers"


def get_game_title(game):
    raw_title = game.get("title") or game.get("good_name") or ""
    return str(raw_title).strip()


def get_cartridge_code(game):
    for key in ("cartridge_code", "serial", "rom_id", "code"):
        val = game.get(key)
        if val and str(val).strip():
            return str(val).strip()
    cover_url = str(game.get("cover_url") or "").strip()
    m = re.search(r"/([^/]+)\.png(?:$|\?)", cover_url, re.IGNORECASE)
    if m:
        return m.group(1)
    return ""


def get_cartridge_image_url(game):
    """Resolve cover URL from game JSON or cartridge code"""
    cover_url = str(game.get("cover_url") or "").strip()
    if cover_url and cover_url != PLACEHOLDER_IMAGE:
        return cover_url

    code = get_cartridge_code(game)
    if code:
        return f"{RAW_BASE_URL}/{code.upper()}.png"

    return PLACEHOLDER_IMAGE


def load_games_data():
    """Load games from JSON file, optionally match local covers if present, and dedupe by title"""
    if not os.path.exists(JSON_FILE):
        print(f"Error: {JSON_FILE} not found!")
        return None

    with open(JSON_FILE, "r", encoding="utf-8") as f:
        games = json.load(f)

    local_cover_codes = set()
    if os.path.exists(LABELS_FOLDER) and os.path.isdir(LABELS_FOLDER):
        cover_files = [
            f for f in os.listdir(LABELS_FOLDER)
            if f.lower().endswith(".png")
        ]
        print(f"Found {len(cover_files)} cover images in {LABELS_FOLDER}/")
        for fname in cover_files:
            code = fname[:-4].strip()
            local_cover_codes.add(code.upper())
            local_cover_codes.add(code.lower())
            if "-" in code:
                parts = code.split("-")
                if len(parts) > 1:
                    without_last = "-".join(parts[:-1])
                    local_cover_codes.add(without_last.upper())
                    local_cover_codes.add(without_last.lower())

    seen_titles = set()
    unique_games = []

    for game in games:
        if not isinstance(game, dict):
            continue
        title = get_game_title(game)
        if not title:
            continue

        title_key = title.lower()
        if title_key in seen_titles:
            continue
        seen_titles.add(title_key)

        code = get_cartridge_code(game)
        if code and not game.get("cartridge_code"):
            game["cartridge_code"] = code

        if local_cover_codes and code:
            matched_local = (
                code.upper() in local_cover_codes
                or code.lower() in local_cover_codes
            )
            if matched_local and not game.get("cover_url"):
                game["cover_url"] = f"{RAW_BASE_URL}/{code.upper()}.png"

        game["good_name"] = title
        game["title"] = title
        unique_games.append(game)

    if len(unique_games) < len(games):
        print(f"Removed {len(games) - len(unique_games)} duplicates/empty entries")

    print(f"Loaded {len(unique_games)} unique games from {JSON_FILE}")
    return unique_games


def generate_html(games):
    """Generate the grid website HTML"""

    games.sort(key=lambda x: get_game_title(x).lower())

    total_games = len(games)
    with_covers = 0
    safe_placeholder = PLACEHOLDER_IMAGE.replace('"', "&quot;")

    html = f"""<!DOCTYPE html>
<html lang="en">

<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <meta name="theme-color" content="#1a1a1a">
  <meta name="description" content="Browse and search {total_games} N64 game covers with instant filtering, zoom, and saved scroll position.">
  <title>N64 Games Collection - {total_games} Games</title>

  <link rel="icon" href="https://raw.githubusercontent.com/igiteam/n64-covers/refs/heads/main/n64-icon.png" type="image/png">
  <link rel="apple-touch-icon" href="https://raw.githubusercontent.com/igiteam/n64-covers/refs/heads/main/n64-icon.png" sizes="180x180">
  <link rel="icon" type="image/png" href="https://raw.githubusercontent.com/igiteam/n64-covers/refs/heads/main/n64-icon.png" sizes="192x192">
  <link rel="icon" type="image/png" href="https://raw.githubusercontent.com/igiteam/n64-covers/refs/heads/main/n64-icon.png" sizes="512x512">
  <meta itemprop="name" content="N64 Games Collection - {total_games} Games">
  <meta property="og:title" content="N64 Games Collection - {total_games} Games">
  <meta property="og:description" content="Browse and search {total_games} N64 game covers with instant filtering, zoom, and saved scroll position.">
  <meta property="og:image" content="https://raw.githubusercontent.com/igiteam/n64-covers/refs/heads/main/n64-icon.png">
  <meta property="og:url" content="">
  <meta property="og:type" content="website">
  <meta name="twitter:title" content="N64 Games Collection - {total_games} Games">
  <meta name="twitter:card" content="summary_large_image">

  <style>
    :root {{
      --zoom: 1;
      color-scheme: dark;
    }}

    *, *::before, *::after {{
      box-sizing: border-box;
    }}

    html {{
      scrollbar-width: thin;
      scrollbar-color: #1a1a1a #000000;
    }}

    html, body {{
      width: 100%;
      min-height: 100vh;
      min-height: 100dvh;
      background-color: #1a1a1a;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
      margin: 0;
      padding: 0 0 calc(64px + env(safe-area-inset-bottom, 0px)) 0;
      overflow-x: hidden;
    }}

    ::-webkit-scrollbar {{
      width: 10px;
      height: 10px;
    }}

    ::-webkit-scrollbar-track {{
      background: #000000;
    }}

    ::-webkit-scrollbar-thumb {{
      background: #1a1a1a;
      border-radius: 6px;
      border: 1px solid #000000;
    }}

    ::-webkit-scrollbar-thumb:hover {{
      background: #2b2b2b;
    }}

    /* Separate top bar with 4px top/bottom and 10px left/right margins */
    #saved-search-container {{
      position: sticky;
      top: 4px;
      z-index: 1000;
      background-color: #1a1a1a;
      margin: 4px 10px;
      padding: 0;
      width: auto;
    }}

    #saved-search-input {{
      padding: 10px;
      width: 100%;
      min-width: 0;
      border: 1px solid #555;
      border-radius: 4px;
      background: #444;
      color: white;
      flex: 1;
      font-size: 16px;
    }}

    .search-row {{
      display: flex;
      align-items: center;
      gap: 10px;
      min-width: 0;
    }}

    .icon {{
      width: 34px;
      height: 34px;
      border-radius: 4px;
      object-fit: cover;
      flex-shrink: 0;
    }}

    #saved-search-input::placeholder {{
      color: #aaa;
    }}

    #saved-results-count {{
      color: white;
      font-size: 14px;
      text-align: center;
      margin-top: 5px;
    }}

    /* Separate grid container below top bar */
    #results {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(calc(200px * var(--zoom)), 1fr));
      gap: calc(10px * var(--zoom));
      max-width: 1400px;
      margin: 4px auto 0;
      padding: 0 14px;
      background-color: #1a1a1a;
      position: relative;
      z-index: 1;
    }}

    .title-card-link {{
      display: block;
      text-decoration: none;
      color: inherit;
      min-width: 0;
    }}

    .title-card {{
      background: #2a2a2a;
      border-radius: 8px;
      overflow: hidden;
      transition: transform 0.2s;
    }}

    .title-card:hover {{
      transform: scale(1.04);
      z-index: 10;
    }}

    .title-card-container {{
      width: 100%;
      position: relative;
    }}

    .title-card-image-container {{
      width: 100%;
      aspect-ratio: 4/3;
      overflow: hidden;
      position: relative;
      background-color: #1a1a1a;
    }}

    .title-card-image-container img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
      transition: opacity 0.25s;
    }}

    .title-card-image-container img.error {{
      opacity: 0.25;
    }}

    .title-card-image-container .fallback-title {{
      position: absolute;
      inset: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      text-align: center;
      padding: 10px;
      box-sizing: border-box;
      background: linear-gradient(135deg, #2a2a2a 0%, #1a1a1a 100%);
      color: #ddd;
      font-size: clamp(11px, calc(13px * var(--zoom)), 17px);
      font-weight: 500;
      word-break: break-word;
      border: 1px solid #333;
    }}

    .fill-color-Playable {{
      background-color: #42991b !important;
      color: white !important;
      font-weight: 700 !important;
    }}

    .card-body {{
      flex: 1 1 auto;
      min-height: 1px;
      padding: calc(0.45rem * var(--zoom)) calc(0.75rem * var(--zoom)) !important;
    }}

    .text-center {{
      text-align: center !important;
    }}

    .py-1 {{
      padding-top: 0.25rem !important;
      padding-bottom: 0.25rem !important;
    }}

    .my-0 {{
      margin-top: 0 !important;
      margin-bottom: 0 !important;
    }}

    small {{
      font-size: clamp(10px, calc(12px * var(--zoom)), 15px);
    }}

    a {{
      text-decoration: none;
      color: inherit;
    }}

    .hidden-game,
    .title-card-link.hidden-game {{
      display: none !important;
    }}

    /* Fixed Bottom Bar: Zoom on left, Go to Top on right (no extra searchbar) */
    .bottom-bar {{
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      width: 100%;
      min-height: calc(46px + env(safe-area-inset-bottom, 0px));
      padding: 6px 14px calc(6px + env(safe-area-inset-bottom, 0px)) 14px;
      z-index: 10001;
      background: rgba(20, 20, 20, 0.95);
      backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px);
      border-top: 1px solid rgba(255, 255, 255, 0.14);
      box-shadow: 0 -4px 16px rgba(0, 0, 0, 0.6);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }}

    .bottom-zoom {{
      display: flex;
      align-items: center;
      gap: 8px;
      min-width: 0;
    }}

    .zoom-icon {{
      color: #bbb;
      font-size: 12px;
      user-select: none;
      flex-shrink: 0;
    }}

    #zoom-slider {{
      width: 120px;
      min-width: 0;
      height: 4px;
      cursor: pointer;
      accent-color: #42991b;
    }}

    #zoom-value {{
      color: #e6e6e6;
      font-size: 12px;
      font-weight: 600;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      min-width: 40px;
      flex-shrink: 0;
    }}

    #scroll-top {{
      background: #42991b;
      color: #ffffff;
      border: none;
      border-radius: 6px;
      height: 30px;
      padding: 0 12px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      flex-shrink: 0;
      transition: background-color 0.2s, transform 0.15s;
    }}

    #scroll-top:hover {{
      background: #357a15;
      transform: translateY(-1px);
    }}

    #scroll-top:active {{
      transform: scale(0.96);
    }}

    @media (max-width: 560px) {{
      #results {{
        padding: 0 8px;
      }}
      #zoom-slider {{
        width: 84px;
      }}
      #zoom-value {{
        font-size: 11px;
        min-width: 34px;
      }}
      #scroll-top {{
        padding: 0 10px;
        font-size: 12px;
      }}
    }}
  </style>
</head>

<body>
  <div id="saved-search-container">
    <div class="search-row">
      <img src="https://raw.githubusercontent.com/igiteam/n64-covers/refs/heads/main/n64-icon.png" class="icon" alt="N64 logo">
      <input type="text" id="saved-search-input" placeholder="Search {total_games} games... (Press '/' to focus)">
      <a href="https://www.aliexpress.com/item/1005007539923790.html" target="_blank" rel="noopener noreferrer">
        <img src="https://raw.githubusercontent.com/igiteam/n64-covers/refs/heads/main/n64-controller.png" class="icon" alt="N64 Controller">
      </a>
      <a href="https://igiteam.github.io/n64magazines" target="_blank" rel="noopener noreferrer">
        <img src="https://raw.githubusercontent.com/igiteam/n64-covers/refs/heads/main/n64-magazine.png" class="icon" alt="N64 Magazine">
      </a>
    </div>
    <div id="saved-results-count"></div>
  </div>

  <div class="row" id="results">
"""

    for game in games:
        title = get_game_title(game).replace('"', "&quot;")
        cartridge_code = get_cartridge_code(game).replace('"', "&quot;")
        cover_url = get_cartridge_image_url(game).replace('"', "&quot;")
        has_real_cover = cover_url != safe_placeholder

        if has_real_cover:
            with_covers += 1

        title_display = "flex" if not has_real_cover else "none"

        html += f"""
    <div class="col px-1 mb-4 title-card" data-title-name="{title}" data-cartridge="{cartridge_code}">
      <a target="_blank" rel="noopener noreferrer" href="https://github.com/igiteam/n64-covers">
        <div class="mx-auto title-card-container">
          <div class="title-card-image-container">
            <img
              src="{cover_url}"
              loading="lazy"
              decoding="async"
              title="{title}"
              alt="{title}"
              data-cartridge="{cartridge_code}"
              data-fallback-src="{safe_placeholder}"
              onerror="
                if (!this.dataset.fallbackApplied) {{
                  this.dataset.fallbackApplied = '1';
                  this.classList.add('error');
                  if (this.dataset.fallbackSrc && this.src !== this.dataset.fallbackSrc) {{
                    this.src = this.dataset.fallbackSrc;
                  }}
                  const fb = this.parentNode.querySelector('.fallback-title');
                  if (fb) fb.style.display = 'flex';
                }} else {{
                  this.classList.add('error');
                  const fb = this.parentNode.querySelector('.fallback-title');
                  if (fb) fb.style.display = 'flex';
                }}
              ">
            <div class="fallback-title" style="display: {title_display};">{title}</div>
          </div>
          <div class="fill-color-Playable card-body text-center py-1 my-0"><small><strong>Play</strong></small></div>
        </div>
      </a>
    </div>"""

    html += f"""
  </div>

  <div class="bottom-bar">
    <div class="bottom-zoom">
      <span class="zoom-icon" title="Smaller covers">▫</span>
      <input type="range" id="zoom-slider" min="50" max="160" value="100" step="5" title="Card Zoom">
      <span class="zoom-icon" title="Larger covers">◻</span>
      <span id="zoom-value">100%</span>
    </div>
    <button id="scroll-top" type="button" title="Go to top">↑ Top</button>
  </div>

  <script>
    const resultsContainer = document.getElementById('results');
    const searchInput = document.getElementById('saved-search-input');
    const resultsCount = document.getElementById('saved-results-count');
    const zoomSlider = document.getElementById('zoom-slider');
    const zoomValueEl = document.getElementById('zoom-value');
    const scrollTopBtn = document.getElementById('scroll-top');

    const ZOOM_STORAGE_KEY = 'n64games-grid-zoom';
    const SCROLL_STORAGE_KEY = 'n64games-scroll-y';

    let currentZoom = 100;
    let isRestoringScroll = false;
    let scrollSaveTimer = null;

    function loadSavedZoom() {{
      try {{
        const saved = localStorage.getItem(ZOOM_STORAGE_KEY);
        if (saved && !isNaN(saved)) {{
          currentZoom = Math.min(160, Math.max(50, parseInt(saved, 10)));
        }}
      }} catch (err) {{}}
      zoomSlider.value = currentZoom;
      zoomValueEl.textContent = currentZoom + '%';
      document.documentElement.style.setProperty('--zoom', currentZoom / 100);
    }}

    function applyZoom(newZoom) {{
      currentZoom = Math.min(160, Math.max(50, parseInt(newZoom, 10) || 100));
      document.documentElement.style.setProperty('--zoom', currentZoom / 100);
      zoomSlider.value = currentZoom;
      zoomValueEl.textContent = currentZoom + '%';
      try {{
        localStorage.setItem(ZOOM_STORAGE_KEY, String(currentZoom));
      }} catch (err) {{}}
    }}

    function saveScrollPosition() {{
      if (isRestoringScroll) return;
      const activeSearch = String(searchInput?.value || '').trim();
      if (activeSearch) return;
      try {{
        const y = Math.max(0, Math.round(window.scrollY || window.pageYOffset || 0));
        localStorage.setItem(SCROLL_STORAGE_KEY, String(y));
      }} catch (err) {{}}
    }}

    function clearSavedScrollPosition() {{
      try {{
        localStorage.removeItem(SCROLL_STORAGE_KEY);
      }} catch (err) {{}}
    }}

    function restoreSavedScrollPosition() {{
      const params = new URLSearchParams(window.location.search);
      if (params.get('search') && params.get('search').trim() !== '') return;
      let savedY = 0;
      try {{
        const raw = localStorage.getItem(SCROLL_STORAGE_KEY);
        if (raw && !isNaN(raw)) {{
          savedY = Math.max(0, parseInt(raw, 10));
        }}
      }} catch (err) {{}}
      if (savedY <= 20) return;

      isRestoringScroll = true;
      requestAnimationFrame(() => {{
        window.scrollTo(0, savedY);
        requestAnimationFrame(() => {{
          window.scrollTo(0, savedY);
          isRestoringScroll = false;
        }});
      }});
    }}

    function wrapCardsWithLinks() {{
      const urlParams = new URLSearchParams(window.location.search);
      const targetUrl = urlParams.get('url');
      const baseTarget = targetUrl ? targetUrl.replace(/\\/$/, '') + '/n64/' : '';

      document.querySelectorAll('.title-card').forEach(card => {{
        if (card.parentElement && card.parentElement.classList.contains('title-card-link')) return;

        const title = card.getAttribute('data-title-name');
        const cartridge = card.getAttribute('data-cartridge');

        const existingInnerLink = card.querySelector('a');
        if (existingInnerLink) {{
          while (existingInnerLink.firstChild) {{
            card.insertBefore(existingInnerLink.firstChild, existingInnerLink);
          }}
          existingInnerLink.remove();
        }}

        let url_path = '';
        if (title) {{
          url_path = title
            .toLowerCase()
            .replace(/[^\\w\\s-]/g, '')
            .replace(/\\s+/g, '-')
            .replace(/-+/g, '-')
            .replace(/^-|-$/g, '');
        }} else if (cartridge) {{
          url_path = cartridge.toLowerCase();
        }}

        if (url_path) {{
          const link = document.createElement('a');
          link.href = baseTarget
            ? baseTarget + url_path
            : 'https://meyt.macosxjs.com/search/' + url_path + ' n64';

          link.className = 'title-card-link';
          link.rel = 'noopener noreferrer';
          link.target = '_blank';

          if (title) link.setAttribute('data-title-name', title);
          if (cartridge) link.setAttribute('data-cartridge', cartridge);

          card.parentNode.insertBefore(link, card);
          link.appendChild(card);
        }}
      }});
    }}

    wrapCardsWithLinks();

    const cardEntries = Array.from(resultsContainer.querySelectorAll(':scope > .title-card-link')).map(link => {{
      const card = link.querySelector('.title-card');
      const titleText = (
        link.getAttribute('data-title-name') ||
        card?.getAttribute('data-title-name') ||
        ''
      ).toLowerCase();
      return {{ link, card, titleText }};
    }});

    let isReordered = false;

    function syncSearchParamToUrl(rawValue) {{
      try {{
        const url = new URL(window.location.href);
        const trimmed = rawValue.trim();
        if (trimmed) {{
          url.searchParams.set('search', trimmed);
        }} else {{
          url.searchParams.delete('search');
        }}
        window.history.replaceState(null, '', url.toString());
      }} catch (err) {{
        // Ignore history restrictions if opened in restricted context
      }}
    }}

    function restoreOriginalOrder() {{
      if (!isReordered) return;
      const frag = document.createDocumentFragment();
      for (let i = 0; i < cardEntries.length; i++) {{
        frag.appendChild(cardEntries[i].link);
      }}
      resultsContainer.appendChild(frag);
      isReordered = false;
    }}

    function applySearchFilter(rawValue, updateUrl = true) {{
      const searchTerm = String(rawValue || '').toLowerCase().trim();

      if (updateUrl) {{
        syncSearchParamToUrl(rawValue || '');
      }}

      if (!searchTerm) {{
        for (let i = 0; i < cardEntries.length; i++) {{
          const entry = cardEntries[i];
          entry.link.classList.remove('hidden-game');
        }}
        restoreOriginalOrder();
        resultsCount.textContent = '';
        restoreSavedScrollPosition();
        return;
      }}

      let matchCount = 0;
      const matchFrag = document.createDocumentFragment();

      for (let i = 0; i < cardEntries.length; i++) {{
        const entry = cardEntries[i];
        const isMatch = entry.titleText.includes(searchTerm);
        entry.link.classList.toggle('hidden-game', !isMatch);
        if (isMatch) {{
          matchCount++;
          matchFrag.appendChild(entry.link);
        }}
      }}

      resultsContainer.prepend(matchFrag);
      isReordered = true;
      resultsCount.textContent = `Found ${{matchCount}} game${{matchCount !== 1 ? 's' : ''}}`;
    }}

    function applySearchFromUrl() {{
      const params = new URLSearchParams(window.location.search);
      const initialSearch = params.get('search');
      if (initialSearch && initialSearch.trim() !== '') {{
        searchInput.value = initialSearch;
        applySearchFilter(initialSearch, false);
        return true;
      }}
      return false;
    }}

    loadSavedZoom();
    if (!applySearchFromUrl()) {{
      restoreSavedScrollPosition();
    }}

    if (zoomSlider) {{
      zoomSlider.addEventListener('input', (e) => {{
        applyZoom(e.target.value);
      }});
    }}

    if (scrollTopBtn) {{
      scrollTopBtn.addEventListener('click', () => {{
        clearSavedScrollPosition();
        window.scrollTo({{ top: 0, behavior: 'smooth' }});
      }});
    }}

    window.addEventListener('scroll', () => {{
      if (isRestoringScroll) return;
      clearTimeout(scrollSaveTimer);
      scrollSaveTimer = setTimeout(saveScrollPosition, 120);
    }}, {{ passive: true }});

    window.addEventListener('pagehide', saveScrollPosition);

    if (searchInput) {{
      searchInput.addEventListener('input', function (e) {{
        applySearchFilter(e.target.value, true);
      }});
    }}

    document.addEventListener('keydown', function(e) {{
      if (e.key === '/' && searchInput && document.activeElement !== searchInput) {{
        e.preventDefault();
        searchInput.focus();
      }}
      if (e.key === 'Escape' && searchInput && document.activeElement === searchInput) {{
        searchInput.value = '';
        applySearchFilter('', true);
        searchInput.blur();
      }}
    }});
  </script>
</body>

</html>
"""

    return html, with_covers


def main():
    print("N64 Games Grid Generator")
    print("=" * 50)

    games = load_games_data()
    if not games:
        return

    print("Generating grid website with cartridge code images...")
    html_content, with_covers = generate_html(games)

    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"Website generated: {OUTPUT_HTML}")
    print(f"\nStatistics:")
    print(f"   - Total games: {len(games)}")
    print(f"   - Games with covers: {with_covers}")
    print(f"\nImage URL format: {RAW_BASE_URL}/[cartridge_code].png")


if __name__ == "__main__":
    main()
