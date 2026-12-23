"""Generate crawler-readable metadata and permanent song links for Pages."""
from pathlib import Path
from html import escape
import json
import re

SITE = Path("site")
ROOT = "https://handapaane.isuru.info/"
CARD = ROOT + "Handapaane-OG.jpg"
HOME = "හඳපානේ – හඳ ගැන ලියැවුණු සිංහල ගීත"
ABOUT = "හඳ පායන හැම රෑම, හිතට ළඟ ගීයක්. හඳ ගැන ලියැවුණු සිංහල ගීත 2,000කට වැඩි එකතුවෙන් ඔබ කැමති ගීත සොයන්න, අහන්න, සුරකින්න."
ALT = "හඳපානේ – පුරහඳ එළිය වැටුණු වැවක් අසල ඔරුවක්"

def tags(song=None):
    title, desc, url = HOME, ABOUT, ROOT
    kind = "website"
    schema = {"@context":"https://schema.org","@type":"WebSite","name":"හඳපානේ","alternateName":"Handapaane","inLanguage":"si-LK"}
    if song:
        name, artist = song.get("s") or song["t"], song.get("a")
        title = " – ".join(filter(None,[name,artist])) + " | හඳපානේ"
        desc = " · ".join(label + " – " + song[k] for label,k in [("ගායනය","a"),("පද රචනය","ly"),("සංගීතය","co")] if song.get(k))
        desc = name + " | " + (desc or "හඳ ගැන ලියැවුණු සිංහල ගීත එකතුවෙන්") + ". හඳපානේ සමඟ තවත් ගීත සොයන්න."
        url += f"song/{song['i']}/"
        kind = "music.song"
        schema.update({"@type":"MusicRecording","name":name,"alternateName":song["t"]})
        if artist:
            schema["byArtist"] = {"name":artist}
    schema.update(url=url,description=desc,image=CARD)
    lines = [f"<title>{escape(title)}</title>",f'<link rel="canonical" href="{url}">']
    fields = {"description":desc,"robots":"index,follow,max-image-preview:large","og:site_name":"හඳපානේ","og:locale":"si_LK","og:type":kind,"og:url":url,"og:title":title,"og:description":desc,"og:image":CARD,"og:image:type":"image/jpeg","og:image:width":"1200","og:image:height":"630","og:image:alt":ALT,"twitter:card":"summary_large_image","twitter:title":title,"twitter:description":desc,"twitter:image":CARD,"twitter:image:alt":ALT}
    for key,val in fields.items():
        attr="property" if key.startswith("og:") else "name"
        lines.append(f'<meta {attr}="{key}" content="{escape(val)}">')
    data=json.dumps(schema,ensure_ascii=False).replace("<",r"\u003c")
    lines.append(f'<script type="application/ld+json">{data}</script>')
    return "\n".join(lines)

def build():
    template=(SITE/"index.html").read_text()
    assert (SITE/"Handapaane-OG.jpg").is_file()
    songs=json.loads((SITE/"songs.json").read_text())
    assert len({s['i'] for s in songs})==len(songs)
    links=[ROOT]
    template=re.sub(r'((?:src|href)=")(?!https?:|#|/)',r'\1../../',template)
    template=template.replace('href="#top"','href="../../"')
    for s in songs:
        assert isinstance(s["i"],int)
        folder=SITE/"song"/str(s["i"])
        folder.mkdir(parents=True,exist_ok=True)
        page=re.sub(r'<!-- meta:start -->.*?<!-- meta:end -->',lambda m:tags(s),template,flags=re.S)
        page=page.replace('id="ntitle">හඳපානේ', 'id="ntitle">'+escape(s.get("s") or s["t"]))
        page=page.replace('එක සඳක් යට සිංහල ගීත',escape(s.get("a") or "හඳපානේ"))
        page=page.replace("ගීත පූරණය වෙමින්…"," · ".join(escape(w) for w in s["w"]))
        assert f'{ROOT}song/{s["i"]}/' in page
        (folder/"index.html").write_text(page)
        links.append(ROOT+f"song/{s['i']}/")
    (SITE/"sitemap.xml").write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"".join(f'<url><loc>{u}</loc></url>\n' for u in links)+'</urlset>')
    (SITE/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {ROOT}sitemap.xml\n")
    print(f"Built {len(songs)} song pages.")

if __name__ == "__main__":
    build()
