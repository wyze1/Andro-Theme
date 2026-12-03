"""Which glyph (a Material Symbols name) each app gets.

Apps come from Lawnicons' appfilter (tools/lawnicons_appfilter.xml), where every
app has a `drawable` id such as "whatsapp" and a display `name`.

1. EXACT: hand-picked glyphs for well-known apps (by drawable id).
2. RULES: keyword rules matched against the words in the id and the name, in order.
Apps that match nothing are left out; launchers then show their normal icon.
"""

import re

EXACT = {
    # Phone basics
    "generic_camera": "photo_camera", "generic_dialer": "call", "generic_settings": "settings",
    "generic_clock": "schedule", "generic_player": "play_circle", "generic_player_pro": "play_circle",
    "generic_files": "folder", "generic_files_pro": "folder",
    "generic_calculator_minus_multi_plus_equal": "calculate",
    "generic_calculator_plus_minus_multi_equal": "calculate",
    "generic_voice_recorder_waves": "mic", "generic_contacts": "contacts", "generic_contacts_pro": "contacts",
    "generic_gallery": "photo_library", "generic_bible": "menu_book", "generic_qr_reader": "qr_code_scanner",
    "generic_qr_reader_pro": "qr_code_scanner", "generic_keyboard": "keyboard", "generic_heart": "favorite",
    "generic_fm_radio": "radio", "generic_fm_radio_pro": "radio", "generic_shell": "terminal",
    "generic_microphone": "mic", "generic_pdf_file": "picture_as_pdf", "generic_pdf_square": "picture_as_pdf",
    "generic_notes": "sticky_note_2", "generic_flashlight": "flashlight_on", "generic_printer": "print",
    "generic_sudoku": "grid_on", "generic_power": "power_settings_new", "generic_grid_3x3": "grid_on",
    "generic_grid_2x2": "grid_view", "generic_compass": "explore", "generic_bubble_shooter": "bubble_chart",
    "generic_lock": "lock", "generic_engine": "build", "generic_email": "mail",
    "generic_quran": "menu_book", "generic_download_arrow": "download", "generic_download_circle": "download",
    "generic_download_shelf": "download", "generic_aid": "medical_services", "generic_piano": "piano",
    "generic_piano_pro": "piano", "generic_mahjong": "casino", "generic_chess": "chess",
    "generic_braces": "data_object", "generic_browser": "language", "generic_audio_editor": "graphic_eq",
    "generic_solitaire": "playing_cards", "generic_search": "search", "generic_earth": "public",
    "generic_earth_pro": "public", "generic_bubble_level": "straighten", "generic_bubble_level_rich": "straighten",
    "generic_rotation": "screen_rotation_up", "generic_checkers": "grid_on", "generic_112": "emergency",
    "generic_voicemail": "voicemail", "generic_voice": "record_voice_over", "generic_pi": "functions",
    "generic_games": "sports_esports", "generic_minesweeper": "flag", "generic_silverware": "restaurant",
    "generic_moon": "dark_mode", "generic_trash_can": "delete", "generic_bluetooth": "bluetooth",
    "generic_scanner": "document_scanner", "generic_background_eraser": "wand_shine",
    "generic_crop": "crop", "generic_book": "menu_book", "generic_card": "credit_card",

    # Google
    "google": "search", "google_phone": "call", "google_contacts": "contacts", "google_messages": "sms",
    "google_chrome": "language", "google_chrome_beta": "language", "google_chrome_dev": "language",
    "google_chrome_canary": "language", "google_maps": "map", "google_photos": "photo",
    "google_drive": "add_to_drive", "google_docs": "description", "google_sheets": "table_chart",
    "google_slides": "slideshow", "google_keep": "lightbulb", "google_calendar": "calendar_month",
    "google_play_store": "shop", "google_play_games": "sports_esports", "google_play_books": "auto_stories",
    "google_translate": "translate", "google_tv": "live_tv", "google_wallet": "account_balance_wallet",
    "google_pay": "payments", "google_home": "home", "google_fit": "directions_run",
    "google_meet": "video_call", "google_chat": "forum", "google_news": "newspaper",
    "google_assistant": "smart_toy", "google_gemini": "wand_stars", "google_lens": "center_focus_strong",
    "google_authenticator": "key", "google_one": "cloud", "google_earth": "public",
    "google_tasks": "task_alt", "google_classroom": "school", "google_voice": "voicemail",
    "google_wallpapers": "wallpaper", "google_passwords": "password", "google_find_hub": "location_on",
    "google_family_link": "family_restroom", "google_health_connect": "health_and_safety",
    "google_gallery": "photo_library", "google_journal": "edit_note", "google_notebooklm": "neurology",
    "gmail": "mail", "youtube": "smart_display", "youtube_music": "music_note", "youtube_kids": "smart_display",
    "youtube_revanced": "smart_display", "youtube_morphe": "smart_display", "android_auto": "directions_car",
    "files_by_google": "folder", "google_files": "folder", "gboard": "keyboard", "snapseed": "tune",
    "waze": "navigation", "google_podcasts": "podcasts", "google_clock": "schedule",
    "google_camera": "photo_camera", "google_calculator": "calculate", "google_recorder": "mic",

    # Samsung stock apps (still on the phone with any launcher)
    "samsung_messages": "sms", "samsung_contacts": "contacts", "samsung_internet": "language",
    "samsung_internet_beta": "language", "samsung_notes": "edit_note", "samsung_health": "favorite",
    "samsung_music": "music_note", "samsung_wallet": "account_balance_wallet", "samsung_email": "mail",
    "samsung_weather": "partly_cloudy_day", "samsung_galaxy_store": "storefront",
    "samsung_galaxy_themes": "palette", "samsung_theme_park": "palette", "samsung_good_lock": "extension",
    "samsung_smartthings": "home", "samsung_members": "groups", "samsung_secure_folder": "folder_managed",
    "samsung_smart_switch": "sync_alt", "samsung_tips": "lightbulb", "samsung_reminder": "notifications",
    "samsung_device_care": "battery_full", "samsung_find": "location_on", "samsung_quick_share": "share",
    "samsung_video_player": "play_circle", "samsung_tv_plus": "live_tv", "samsung_game_launcher": "sports_esports",
    "samsung_kids": "child_care", "samsung_pass": "password", "samsung_expert_raw": "camera",
    "samsung_studio": "movie_edit", "samsung_assistant": "smart_toy", "samsung_bixby_voice": "record_voice_over",
    "samsung_bixby_vision": "center_focus_strong", "samsung_digital_wellbeing": "self_improvement",
    "samsung_modes_and_routines": "routine", "samsung_interpreter": "translate", "samsung_user_manual": "help",
    "samsung_shop": "shopping_bag", "samsung_flow": "devices", "samsung_home": "home",
    "samsung_quick_measure": "straighten", "samsung_food": "restaurant", "samsung_ar_zone": "view_in_ar",
    "samsung_edgelighting": "highlight", "samsung_pentastic": "draw", "samsung_finder": "search",

    # Microsoft
    "microsoft_outlook": "mail", "microsoft_teams": "groups", "microsoft_word": "description",
    "microsoft_excel": "table_chart", "microsoft_powerpoint": "slideshow", "microsoft_onedrive": "cloud",
    "microsoft_onenote": "edit_note", "microsoft_edge": "language", "microsoft_edge_beta": "language",
    "microsoft_edge_dev": "language", "microsoft_edge_canary": "language", "microsoft_bing": "search",
    "microsoft_copilot": "wand_stars", "microsoft_authenticator": "key", "microsoft_to_do": "task_alt",
    "microsoft_swiftkey": "keyboard", "microsoft_swiftkey_beta": "keyboard", "microsoft_launcher": "home",
    "microsoft_lens": "document_scanner", "microsoft_translator": "translate", "microsoft_solitaire": "playing_cards",
    "microsoft_defender": "shield", "microsoft_msn": "newspaper", "microsoft_link_to_windows": "devices",
    "microsoft_planner": "view_kanban", "microsoft_whiteboard": "draw",

    # Chat and social
    "whatsapp": "chat", "whatsapp_business": "chat", "telegram": "send", "signal": "chat_bubble",
    "discord": "headset_mic", "messenger": "forum", "facebook": "thumb_up", "instagram": "photo_camera",
    "snapchat": "photo_camera_front", "x": "tag", "twitter": "tag", "reddit": "forum", "linkedin": "work",
    "tiktok": "music_video", "threads": "alternate_email", "pinterest": "keep", "tumblr": "article",
    "viber": "call", "skype": "video_call", "zoom": "video_call", "slack": "tag", "wechat": "chat",
    "line": "chat", "kakaotalk": "chat", "vk": "groups", "bluesky": "cloud", "mastodon": "forum",
    "tinder": "local_fire_department", "bumble": "favorite", "hinge": "favorite", "grindr": "favorite",
    "textra_sms": "sms", "qksms": "sms", "messages": "sms", "twitch": "live_tv", "kick": "live_tv",
    "quora": "help", "nextdoor": "home", "life360": "location_on", "be_real": "photo_camera",

    # Media
    "spotify": "graphic_eq", "apple_music": "music_note", "soundcloud": "cloud", "deezer": "music_note",
    "tidal": "music_note", "amazon_music": "music_note", "pandora": "radio", "shazam": "music_note",
    "pocket_casts": "podcasts", "audible": "headphones", "netflix": "movie", "disney_plus": "movie",
    "hbo_max": "movie", "max": "movie", "hulu": "live_tv", "prime_video": "movie",
    "amazon_prime_video": "movie", "paramount_plus": "movie", "peacock": "live_tv", "plex": "play_circle",
    "vlc": "play_circle", "mx_player": "play_circle", "crunchyroll": "live_tv", "kodi": "live_tv",
    "newpipe": "smart_display", "libretube": "smart_display", "capcut": "movie_edit",
    "poweramp_equalizer": "equalizer", "poweramp": "music_note", "tunein_radio": "radio",
    "kindle": "auto_stories", "goodreads": "menu_book", "wattpad": "auto_stories", "webtoon": "auto_stories",
    "pixiv": "brush", "ibis_paint": "brush", "picsart": "wand_shine", "canva": "palette",
    "lightroom": "tune", "adobe_lightroom": "tune", "vsco": "filter", "touchretouch": "healing",

    # Shopping, food, money, travel
    "amazon": "shopping_cart", "amazon_shopping": "shopping_cart", "ebay": "sell", "etsy": "storefront",
    "aliexpress": "shopping_cart", "temu": "shopping_cart", "shein": "checkroom", "walmart": "shopping_cart",
    "target": "adjust", "costco": "grocery", "ikea": "chair", "uniqlo": "checkroom",
    "starbucks": "local_cafe", "mcdonalds": "lunch_dining", "burger_king": "lunch_dining", "kfc": "lunch_dining",
    "subway": "lunch_dining", "taco_bell": "lunch_dining", "dominos_pizza": "local_pizza",
    "pizza_hut": "local_pizza", "doordash": "moped", "uber_eats": "moped",
    "grubhub": "moped", "just_eat": "moped", "deliveroo": "moped",
    "instacart": "grocery", "uber": "local_taxi", "lyft": "local_taxi", "bolt": "local_taxi",
    "grab": "local_taxi", "airbnb": "cottage", "booking": "hotel", "expedia": "flight",
    "skyscanner": "flight", "tripadvisor": "travel_explore", "paypal": "payments", "venmo": "payments",
    "cash_app": "attach_money", "revolut": "credit_card", "wise": "currency_exchange", "chime": "savings",
    "coinbase": "currency_bitcoin", "binance": "currency_bitcoin", "robinhood": "show_chart",
    "american_express_amex": "credit_card", "chase": "account_balance", "wells_fargo": "account_balance",
    "bank_of_america": "account_balance", "capital_one": "credit_card", "duolingo": "translate",
    "khan_academy": "school", "photomath": "functions", "chatgpt": "wand_stars", "claude": "wand_stars",
    "perplexity": "wand_stars", "fitbit": "monitor_heart", "strava": "directions_run",
    "myfitnesspal": "nutrition", "headspace": "self_improvement", "calm": "spa",
    "accuweather": "partly_cloudy_day", "the_weather_channel": "partly_cloudy_day",

    # Tools
    "lawnchair": "home", "nova_launcher": "home", "app_launcher": "apps", "termux": "terminal",
    "magisk": "admin_panel_settings", "firefox": "local_fire_department", "firefox_beta": "local_fire_department",
    "firefox_nightly": "local_fire_department", "fennec": "local_fire_department", "ironfox": "local_fire_department",
    "brave": "shield", "duckduckgo": "search", "opera": "language", "vivaldi": "language",
    "tor_browser": "visibility_off", "proton_mail": "mail", "proton_vpn": "vpn_lock", "nordvpn": "vpn_lock",
    "bitwarden": "password", "1password": "password", "keepass2android": "password", "authy": "key",
    "dropbox": "cloud", "mega": "cloud", "box": "cloud", "notion": "article", "evernote": "edit_note",
    "obsidian": "diamond", "todoist": "task_alt", "ticktick": "task_alt", "trello": "view_kanban",
    "wps_office": "description", "adobe_acrobat": "picture_as_pdf", "camscanner": "document_scanner",
    "github": "code", "syncthing": "sync", "localsend": "share", "zedge": "wallpaper",
    "simple_notes": "sticky_note_2", "simple_calendar": "calendar_month", "simple_gallery_pro": "photo_library",
    "simple_calculator": "calculate", "fossify_gallery": "photo_library", "fossify_file_manager": "folder",
    "fossify_camera": "photo_camera", "music_player": "music_note", "headphones": "headphones",
    "tasks": "task_alt", "pencil": "edit", "house": "home", "scanner": "document_scanner",
    "wallet": "account_balance_wallet", "ruler": "straighten", "image_toolbox": "image",
    "minecraft": "deployed_code", "roblox": "sports_esports", "pokemon_go": "sports_esports",
    "chess_com": "chess", "lichess": "chess", "_2048": "grid_view",
}

# (glyph, keywords). A keyword matches a whole word of the app's id or name;
# "word*" matches words that start with it; "a b" matches the words next to each other.
RULES = [
    ("wallpaper", ["wallpaper*", "wall paper", "walls", "backdrop*", "live wallpaper"]),
    ("palette", ["theme*", "icon pack", "icons", "iconpack", "kwgt", "klwp", "widget*"]),
    ("calendar_month", ["calendar*", "agenda", "planner"]),
    ("alarm", ["alarm*"]),
    ("timer", ["timer", "stopwatch", "pomodoro"]),
    ("schedule", ["clock", "time"]),
    ("photo_camera", ["camera*", "cam", "selfie"]),
    ("wand_shine", ["photo editor", "editor photo", "retouch", "filter*", "beauty"]),
    ("photo_library", ["gallery", "album*", "photos", "photo"]),
    ("movie_edit", ["video editor", "video maker", "editor video", "slideshow maker", "montage"]),
    ("videocam", ["screen recorder", "recorder screen", "screenrecorder"]),
    ("mic", ["recorder", "voice recorder", "dictaphone", "microphone"]),
    ("music_note", ["music", "musica", "musik", "mp3", "song*", "lyric*", "audio player", "musicplayer"]),
    ("equalizer", ["equalizer", "eq", "bass", "boost*"]),
    ("podcasts", ["podcast*", "antennapod"]),
    ("radio", ["radio", "fm"]),
    ("headphones", ["headphone*", "earbuds", "buds", "headset", "audio"]),
    ("piano", ["piano", "guitar*", "drum*", "tuner", "metronome"]),
    ("play_circle", ["player", "video", "videos", "mkv", ]),
    ("live_tv", ["tv", "iptv", "stream*", "anime", "cinema", "series"]),
    ("movie", ["movie*", "film*", "box office", "ticket*"]),
    ("auto_stories", ["comic*", "manga*", "ebook*", "reader", "novel*", "audiobook*"]),
    ("menu_book", ["book*", "bible", "quran", "library", "dictionary", "wiki*", "wikipedia"]),
    ("newspaper", ["news", "newspaper", "times", "journal", "magazine", "rss", "feed*"]),
    ("sms", ["sms", "messages", "messaging", "mms"]),
    ("chat", ["chat*", "messenger", "gram", "*gram", "im"]),
    ("forum", ["forum*", "community", "reddit*", "lemmy", "discuss*"]),
    ("call", ["phone", "dialer", "dialler", "call*", "caller*", "voip"]),
    ("video_call", ["meet*", "meeting*", "conference", "zoom", "video call"]),
    ("contacts", ["contact*", "people", "phonebook"]),
    ("mail", ["mail*", "email", "e mail", "inbox", "outlook"]),
    ("groups", ["social", "friends", "dating", "team", "teams"]),
    ("language", ["browser*", "web", "internet", "chrome*", "chromium"]),
    ("search", ["search*", "finder", "find"]),
    ("vpn_lock", ["vpn*", "proxy", "tunnel*", "wireguard", "openvpn", "tor"]),
    ("shield", ["security", "antivirus", "secure", "guard*", "defender", "firewall", "adblock*", "blocker"]),
    ("password", ["password*", "pass", "vault", "keepass*", "keychain"]),
    ("keyboard", ["keyboard*", "ime", "typing"]),
    ("key", ["authenticator", "2fa", "otp", "auth", "key*"]),
    ("lock", ["lock*", "applock", "locker"]),
    ("folder", ["file*", "files", "explorer", "manager", "storage", "documents"]),
    ("cloud", ["cloud*", "drive", "backup", "sync", "nextcloud", "onedrive"]),
    ("download", ["download*", "downloader", "torrent*", "dl"]),
    ("share", ["share*", "transfer", "send", "nearby"]),
    ("picture_as_pdf", ["pdf"]),
    ("document_scanner", ["scanner", "scan*", "ocr"]),
    ("qr_code_scanner", ["qr", "barcode"]),
    ("description", ["doc", "docs", "document", "office", "word", "writer", "docx"]),
    ("table_chart", ["sheet*", "excel", "spreadsheet*", "xls*", "csv"]),
    ("slideshow", ["slides", "presentation*", "powerpoint", "ppt*"]),
    ("sticky_note_2", ["note*", "notepad", "memo*", "notebook"]),
    ("task_alt", ["task*", "todo", "to do", "checklist", "habit*", "reminder*", "goals"]),
    ("calculate", ["calculator*", "calc", "calculate", "math*", "converter", "unit*"]),
    ("translate", ["translate*", "translator", "language*", "learn english", "lingo*"]),
    ("school", ["school", "learn*", "edu*", "academy", "course*", "study", "student*", "university", "college", "classroom", "tutor*", "exam*", "quiz*"]),
    ("home", ["launcher*", "home", "smart home", "smarthome", "house"]),
    ("terminal", ["terminal", "shell", "termux", "adb", "ssh", "console"]),
    ("code", ["code*", "coding", "developer*", "dev", "programming", "ide", "git*", "python", "java", "html", "json"]),
    ("admin_panel_settings", ["root*", "magisk*", "su", "xposed", "lsposed", "shizuku", "kernel*", "module*"]),
    ("battery_full", ["battery", "charge*", "charging", "power"]),
    ("wifi", ["wifi", "wi fi", "wlan", "router", "network*", "hotspot"]),
    ("speed", ["speed*", "speedtest", "benchmark*", "antutu", "ping"]),
    ("sim_card", ["sim", "telecom", "telekom", "airtel", "vodafone", "carrier", "jio", "t mobile", "verizon", "orange", "o2", "telcel", "claro", "movistar", "tim", "telenor", "mts", "beeline", "megafon", "airtel"]),
    ("bluetooth", ["bluetooth", "bt"]),
    ("settings_remote", ["remote", "ir", "tv remote", "controller"]),
    ("settings", ["settings", "setting", "setup", "config*", "tweak*", "control", "customization"]),
    ("cleaning_services", ["clean*", "cleaner", "junk", "booster", "optimizer"]),
    ("flashlight_on", ["flashlight", "torch", "flash"]),
    ("explore", ["compass", "explore"]),
    ("map", ["map*", "maps", "gps", "navigation", "navigator", "navi", "route*", "offline maps", "osm*"]),
    ("location_on", ["location", "geo*", "family locator"]),
    ("directions_bus", ["bus", "transit", "metro", "transport*", "tram"]),
    ("train", ["train*", "rail*", "railway*", "irctc"]),
    ("flight", ["flight*", "air", "airline*", "airlines", "airways", "airport", "fly*"]),
    ("hotel", ["hotel*", "booking", "trip*", "travel*", "tour*", "holiday*", "vacation"]),
    ("local_taxi", ["taxi", "cab", "ride*", "uber", "lyft", "driver"]),
    ("directions_car", ["car", "cars", "auto", "vehicle*", "drive", "driving", "motor*", "parking"]),
    ("pedal_bike", ["bike*", "bicycle", "cycling", "scooter*"]),
    ("local_gas_station", ["fuel", "gas", "petrol", "ev"]),
    ("local_shipping", ["delivery", "parcel*", "package*", "courier", "shipping", "post", "dhl", "dpd", "fedex", "ups", "usps", "logistics"]),
    ("local_pizza", ["pizza*"]),
    ("local_cafe", ["coffee", "cafe", "caf", "tea", "starbucks"]),
    ("lunch_dining", ["burger*", "chicken", "fast food", "kfc"]),
    ("moped", ["food delivery", "eats", "eat", "swiggy", "zomato", "glovo", "foodpanda"]),
    ("restaurant", ["recipe*", "cook*", "kitchen", "meal*", "food*", "restaurant*", "dine", "dining"]),
    ("grocery", ["grocery", "groceries", "supermarket", "market", "mart", "mercado", "carrefour", "auchan", "lidl", "aldi", "tesco"]),
    ("shopping_bag", ["shop*", "store", "shopping", "mall", "buy", "deal*", "sale", "coupon*", "fashion", "outlet"]),
    ("account_balance", ["bank*", "banking", "credit union", "finance*", "financial"]),
    ("credit_card", ["card*", "credit", "debit", "visa", "mastercard"]),
    ("payments", ["pay*", "payment*", "upi", "money", "cash", "transfer money", "remit*"]),
    ("account_balance_wallet", ["wallet*", "budget*", "expense*", "spending"]),
    ("currency_bitcoin", ["crypto*", "bitcoin*", "btc", "coin*", "ethereum", "blockchain", "web3"]),
    ("show_chart", ["stock*", "trading", "trade*", "invest*", "broker*", "forex", "market*", "portfolio"]),
    ("receipt_long", ["invoice*", "receipt*", "bill*", "tax*"]),
    ("work", ["job*", "jobs", "work*", "career*", "hr", "recruit*", "employ*"]),
    ("favorite", ["health*", "heart*", "love", "care", "period", "cycle", "pregnancy", "baby"]),
    ("medical_services", ["doctor*", "medical", "medic*", "hospital", "clinic", "pharmacy", "pharma*", "drug*", "telehealth"]),
    ("fitness_center", ["fitness", "gym", "workout*", "exercise*", "training", "muscle"]),
    ("directions_run", ["run*", "running", "walk*", "step*", "pedometer", "steps", "jog*"]),
    ("self_improvement", ["meditat*", "mindful*", "yoga", "relax*", "wellbeing", "zen"]),
    ("bedtime", ["sleep*", "dream*", "bedtime", "night"]),
    ("water_drop", ["water", "hydrat*", "drink*"]),
    ("partly_cloudy_day", ["weather*", "forecast*", "rain*", "climate", "meteo*"]),
    ("sports_soccer", ["football", "soccer", "fifa", "fotmob", "livescore*", "sport*", "score*", "cricket", "nba", "nfl", "espn"]),
    ("chess", ["chess"]),
    ("playing_cards", ["solitaire", "poker", "card game", "cards", "blackjack", "uno"]),
    ("casino", ["casino", "dice", "ludo", "slots", "lottery", "bet", "bets", "betting"]),
    ("extension", ["puzzle*", "jigsaw", "sudoku", "crossword*", "word game", "wordle", "2048", "block*", "tile*", "match 3"]),
    ("sports_esports", ["game*", "games", "gaming", "play", "arcade", "emulator*", "emu", "rpg", "craft*", "simulator", "racing", "shooter", "clash", "legends", "royale", "impact", "pubg", "battle*", "war", "wars", "hero*", "quest", "dungeon*", "zombie*", "survival", "tycoon", "idle", "run", "rush"]),
    ("child_care", ["kid*", "kids", "child*", "parent*", "family", "baby"]),
    ("pets", ["pet", "pets", "dog*", "cat", "cats", "vet"]),
    ("brush", ["draw*", "paint*", "sketch*", "art", "artist", "pixel art", "doodle"]),
    ("palette", ["color*", "colour*", "design*"]),
    ("image", ["image*", "picture*", "pic", "pics", "img", "photo*"]),
    ("wand_stars", ["ai", "gpt", "chatgpt", "assistant*", "copilot", "gemini", "bot", "llm"]),
    ("record_voice_over", ["voice", "speech", "tts", "speak*"]),
    ("notifications", ["notif*", "notification*", "alert*"]),
    ("accessibility_new", ["accessib*", "a11y", "talkback"]),
    ("emergency", ["emergency", "sos", "police", "safety", "112", "911"]),
    ("church", ["church", "prayer*", "pray", "islam*", "muslim", "catholic", "christian", "hindu*", "salah", "namaz"]),
    ("public", ["earth", "world", "globe", "global"]),
    ("apps", ["app", "apps", "apk*", "package*", "installer", "store apps", "market apps"]),
]

_word = re.compile(r"[a-z0-9]+")


VARIANT = {"beta", "alpha", "dev", "nightly", "canary", "debug", "lite", "pro", "plus", "free",
           "premium", "mod", "legacy", "preview", "go", "new", "the", "my", "for", "and", "of", "by"}


def words(text):
    return [w for w in _word.findall(text.lower()) if w not in VARIANT]


def _compile(keyword):
    parts = keyword.split()
    return [(p[:-1], "prefix") if p.endswith("*") and not p.startswith("*") else
            (p[1:], "suffix") if p.startswith("*") else (p, "exact") for p in parts]


_RULES = [(glyph, [_compile(k) for k in kws]) for glyph, kws in RULES]


def _match(seq, pattern):
    n = len(pattern)
    for i in range(len(seq) - n + 1):
        ok = True
        for w, (p, kind) in zip(seq[i:i + n], pattern):
            if kind == "exact" and w != p or kind == "prefix" and not w.startswith(p) \
                    or kind == "suffix" and not (w.endswith(p) and w != p):
                ok = False
                break
        if ok:
            return True
    return False


def glyph_for(drawable, names):
    if drawable in EXACT:
        return EXACT[drawable]
    if drawable.startswith("generic_alphabet_"):
        return None
    seqs = [words(drawable.replace("_", " "))] + [words(n) for n in names]
    for glyph, patterns in _RULES:
        for pat in patterns:
            if any(_match(s, pat) for s in seqs):
                return glyph
    return None
