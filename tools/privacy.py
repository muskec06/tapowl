# SPDX-License-Identifier: AGPL-3.0-or-later
"""Privacy policy pages (EN/TR) for store candidates, and the data safety answers.

Usage:
  python3 tools/privacy.py <id> --out DIR    write DIR/index.html (en) and DIR/tr/index.html
  python3 tools/privacy.py check [<id>]      every candidate renders, has its Play
                                             graphics and an up-to-date console.md; data
                                             safety covers every plugin in plugins.json

The page is generated from game.json (ads, purchases), store/listing.json (titles) and
docs/publisher.json (publisher, contact, date). The web site puts it at
<site>/<id>/privacy/; that URL goes into Play Console. The text states what the build
does: progress stays on the device, no own server or analytics, AdMob (with Google's
consent form) and Google Play Billing only in the store build. Final wording is the
user's decision (step phase-7/07).
"""

import argparse
import html
import json
import sys
from pathlib import Path

import manifest

ROOT = Path(__file__).resolve().parent.parent
LOCALES = ("en", "tr")

# Play Console data safety answers per pinned plugin (tools/plugins.json), from what each
# SDK sends to Google. The game itself sends nothing anywhere (fake analytics, local save).
DATA_SAFETY = {
    "admob": {
        "sdk": "Google Mobile Ads SDK with UMP (AdMob)",
        "collected": ["Location: approximate location (from IP address)",
                      "Device or other IDs: advertising ID, app set ID",
                      "App activity: app interactions (ad views and taps)",
                      "App info and performance: diagnostics, crash logs"],
        "shared": "yes, with Google (ad serving and measurement)",
        "purposes": ["Advertising or marketing", "Analytics", "Fraud prevention, security, and compliance"],
        "optional": "no (ads are part of the free game; personalization follows the consent "
                    "form and is off for players under 18)",
        "encrypted": "yes",
    },
    "billing": {
        "sdk": "Google Play Billing Library",
        "collected": ["Financial info: purchase history (handled by Google Play)"],
        "shared": "no (Google Play processes the payment; the game keeps only the result on the device)",
        "purposes": ["App functionality"],
        "optional": "yes (only when the player buys Remove ads)",
        "encrypted": "yes",
    },
}

TEXT = {
    "en": {
        "lang": "en", "title": "{game} — Privacy policy", "updated": "Last updated: {date}",
        "intro": "{game} is a game by {publisher}. This page explains what data the game uses. "
                 "Questions: <a href=\"mailto:{email}\">{email}</a>.",
        "device_h": "Data on your device",
        "device": "Your progress and settings are saved only on your device. We have no "
                  "account system and no server of our own, and the game sends no analytics "
                  "to us. Uninstalling the game deletes this data.",
        "ads_h": "Advertising (Google AdMob)",
        "ads": "The Android version shows ads from Google AdMob: optional videos you choose to "
               "watch, and short ads between levels. To serve and measure ads, Google may "
               "collect your device's advertising ID, your IP address (approximate location) "
               "and how you interact with ads. On the first start the game asks whether you are "
               "under 18. Your answer is stored on your device. If you are under 18, we tell "
               "Google so with each ad request; Google then shows you no personalized ads and "
               "your advertising ID is not sent. In that case the consent form is not shown "
               "either. In the EEA, the UK and Switzerland the game asks "
               "for your consent through Google's consent form before any ad is requested; "
               "you can change your choice at any time under Settings → Privacy options. You "
               "can reset or delete your advertising ID in your device settings. See "
               "<a href=\"https://policies.google.com/technologies/partner-sites\">how Google "
               "uses data from apps that use its services</a>.",
        "buy_h": "Purchases (Google Play)",
        "buy": "Purchases such as Remove ads are processed by Google Play. We never see your "
               "payment details; the game only learns whether the purchase succeeded and keeps "
               "that on your device. See the <a href=\"https://policies.google.com/privacy\">"
               "Google Privacy Policy</a>.",
        "web_h": "Web demo",
        "web": "The web demo shows no ads and offers no purchases. It is hosted on GitHub "
               "Pages, which may log technical data such as IP addresses (<a href=\"https://"
               "docs.github.com/site-policy/privacy-policies/github-general-privacy-statement\">"
               "GitHub Privacy Statement</a>).",
        "kids_h": "Children",
        "kids": "The game is not directed at children under 13, and we do not knowingly "
                "collect personal data from them.",
        "change_h": "Changes and contact",
        "change": "We will update this page when the game changes how it uses data; the date "
                  "above shows the latest version. Contact: <a href=\"mailto:{email}\">{email}"
                  "</a>.",
        "other": "Türkçe",
    },
    "tr": {
        "lang": "tr", "title": "{game} — Gizlilik politikası", "updated": "Son güncelleme: {date}",
        "intro": "{game}, {publisher} tarafından yapılmış bir oyundur. Bu sayfa oyunun hangi "
                 "verileri kullandığını açıklar. Sorular için: <a href=\"mailto:{email}\">"
                 "{email}</a>.",
        "device_h": "Cihazınızdaki veriler",
        "device": "İlerlemeniz ve ayarlarınız yalnızca cihazınızda saklanır. Hesap sistemimiz "
                  "ve kendi sunucumuz yoktur; oyun bize analiz verisi göndermez. Oyunu "
                  "kaldırmak bu verileri siler.",
        "ads_h": "Reklamlar (Google AdMob)",
        "ads": "Android sürümü Google AdMob reklamları gösterir: izlemeyi sizin seçtiğiniz "
               "isteğe bağlı videolar ve bölümler arasında kısa reklamlar. Reklamları sunmak ve "
               "ölçmek için Google, cihazınızın reklam kimliğini, IP adresinizi (yaklaşık konum) "
               "ve reklamlarla etkileşiminizi toplayabilir. Oyun, ilk açılışta 18 yaşından küçük "
               "olup olmadığınızı sorar. Yanıtınız cihazınızda saklanır. 18 yaşından küçükseniz "
               "bunu Google'a reklam isteğiyle bildiririz; Google size kişiselleştirilmiş reklam "
               "göstermez ve reklam kimliğiniz gönderilmez. Bu durumda onay formu da "
               "gösterilmez. AEA, Birleşik Krallık ve İsviçre'de "
               "oyun, herhangi bir reklam istemeden önce Google'ın onay formuyla izninizi ister; "
               "seçiminizi istediğiniz zaman Ayarlar → Gizlilik seçenekleri bölümünden "
               "değiştirebilirsiniz. Reklam kimliğinizi cihaz ayarlarından sıfırlayabilir veya "
               "silebilirsiniz. Ayrıntılar: <a href=\"https://policies.google.com/technologies/"
               "partner-sites?hl=tr\">Google'ın, hizmetlerini kullanan uygulamalardan gelen "
               "verileri nasıl kullandığı</a>.",
        "buy_h": "Satın almalar (Google Play)",
        "buy": "Reklamları kaldırma gibi satın almalar Google Play tarafından işlenir. Ödeme "
               "bilgilerinizi hiçbir zaman görmeyiz; oyun yalnızca satın almanın başarılı olup "
               "olmadığını öğrenir ve bunu cihazınızda saklar. Ayrıntılar: <a href=\"https://"
               "policies.google.com/privacy?hl=tr\">Google Gizlilik Politikası</a>.",
        "web_h": "Web demosu",
        "web": "Web demosu reklam göstermez ve satın alma sunmaz. GitHub Pages üzerinde "
               "yayınlanır; GitHub, IP adresi gibi teknik verileri kaydedebilir (<a href=\""
               "https://docs.github.com/site-policy/privacy-policies/github-general-privacy-"
               "statement\">GitHub Gizlilik Bildirimi</a>).",
        "kids_h": "Çocuklar",
        "kids": "Oyun 13 yaşından küçük çocuklara yönelik değildir ve onlardan bilerek kişisel "
                "veri toplamayız.",
        "change_h": "Değişiklikler ve iletişim",
        "change": "Oyunun veri kullanımı değişirse bu sayfayı güncelleriz; yukarıdaki tarih en "
                  "son sürümü gösterir. İletişim: <a href=\"mailto:{email}\">{email}</a>.",
        "other": "English",
    },
}


class PrivacyError(Exception):
    pass


def publisher(root=ROOT):
    path = Path(root) / "docs" / "publisher.json"
    if not path.exists():
        raise PrivacyError("docs/publisher.json missing (publisher name and contact)")
    data = json.loads(path.read_text())
    missing = [k for k in ("name", "email", "updated") if not str(data.get(k, "")).strip()]
    if missing:
        raise PrivacyError(f"docs/publisher.json lacks {', '.join(missing)}")
    return data


def candidate(data):
    return bool(data.get("release", {}).get("android_plugins"))


def titles(game_dir, data):
    path = Path(game_dir) / "store" / "listing.json"
    found = json.loads(path.read_text())["locales"] if path.exists() else {}
    return {loc: found.get(loc, {}).get("title") or data["title"] for loc in LOCALES}


def sections(data):
    """Which paragraphs this game needs, from its monetization."""
    money = data.get("monetization", {})
    out = ["device"]
    if money.get("rewarded") or money.get("interstitial"):
        out.append("ads")
    if money.get("products"):
        out.append("buy")
    return out + ["web", "kids", "change"]


def render(game_dir, root=ROOT):
    """{locale: html} for games/<id>."""
    game_dir = Path(game_dir)
    data = manifest.load(game_dir / "game.json")
    pub = publisher(root)
    names = titles(game_dir, data)
    pages = {}
    for loc in LOCALES:
        t = TEXT[loc]
        fill = {"game": html.escape(names[loc]), "publisher": html.escape(pub["name"]),
                "email": html.escape(pub["email"]), "date": html.escape(pub["updated"])}
        body = "\n".join(f"<h2>{t[k + '_h']}</h2>\n<p>{t[k].format(**fill)}</p>"
                         for k in sections(data))
        other = "tr/" if loc == "en" else "../"
        pages[loc] = f"""<!DOCTYPE html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t['title'].format(**fill)}</title>
<style>
body {{ font-family: system-ui, sans-serif; max-width: 40rem; margin: 2rem auto; padding: 0 1rem; line-height: 1.5; }}
small {{ color: #666; }}
</style>
</head>
<body>
<p><a href="{other}">{t['other']}</a></p>
<h1>{t['title'].format(**fill)}</h1>
<p><small>{t['updated'].format(**fill)}</small></p>
<p>{t['intro'].format(**fill)}</p>
{body}
</body>
</html>
"""
    return pages


def write(game_dir, out, root=ROOT):
    out = Path(out)
    for loc, page in render(game_dir, root).items():
        folder = out if loc == "en" else out / loc
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(page)
    return out / "index.html"


def problems(game_dir, root=ROOT):
    """Reasons a store candidate has no valid privacy page (empty when fine)."""
    try:
        pages = render(game_dir, root)
    except (PrivacyError, manifest.ManifestError, KeyError, ValueError) as exc:
        return [f"privacy page: {exc}"]
    return [f"privacy page ({loc}) has an unfilled placeholder"
            for loc, page in pages.items() if "{" in page.split("<body>", 1)[1]]


def plugin_gaps(root=ROOT):
    pins = json.loads((Path(root) / "tools" / "plugins.json").read_text())["plugins"]
    return [f"data safety answers missing for plugin {name}" for name in pins if name not in DATA_SAFETY]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id")
    parser.add_argument("target", nargs="?")
    parser.add_argument("--out")
    args = parser.parse_args(argv)
    if args.id == "check":
        import registry
        ids = [args.target] if args.target else [g["id"] for g in registry.load_games(ROOT)]
        bad = plugin_gaps()
        for gid in ids:
            data = manifest.load(ROOT / "games" / gid / "game.json")
            if candidate(data):
                import playconsole
                import store
                bad += [f"{gid}: {p}" for p in problems(ROOT / "games" / gid)]
                bad += [f"{gid}: {p}" for p in store.graphics_problems(ROOT / "games" / gid)]
                old = playconsole.stale(gid)
                bad += [f"{gid}: {old}"] if old else []
        for line in bad:
            print(f"FAIL {line}", file=sys.stderr)
        print("privacy ok" if not bad else f"{len(bad)} problem(s)")
        return 1 if bad else 0
    if not args.out:
        parser.error("--out DIR")
    print(write(ROOT / "games" / args.id, args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
