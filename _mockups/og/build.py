# Builds one 1200x630 share-card page per site page; render.sh screenshots them to /Images/og-*.jpg
import html, json
PAGES = [
 # slug, page label, headline, images (1 = photo panel, 4 = mosaic), object-position
 ('home','Video · Web · Design · Strategy','Creative support, built around your story.',['On Set.webp'],'50% 40%'),
 ('about','About','Creator. Collaborator. Partner.',['Scan The Sky Show.webp'],'50% 40%'),
 ('work','Work','Work worth talking about.',['Interview Reel Poster.webp','Product Reel Poster.webp','Don Ruperto Catalog Cover.webp','Jennings Hero.webp'],'50% 50%'),
 ('contact','Contact','Every project starts with a conversation.',['Sabrina Dear Hope.webp'],'50% 40%'),
 ('newsletter','Newsletter','Stay in the loop.',['Paul Smiling.webp'],'58% 30%'),
 ('blog','Blog','Latest from FCS.',['Don Ruperto Thumbnail.webp','Matec Blog Thumbnail.webp','Dear Hope Blog Thumbnail.webp','HBZ Blog 2.webp'],'50% 50%'),
 ('services','Services','Most clients hire me for one thing. Then they stay.',['Tata and Howard Still.webp','Olympic Wine Website.webp','hbz-catalog-example.webp','Helping Zach.webp'],'50% 40%'),
 ('video','Video & Photo','Stories worth watching.',['HBZ Relaunch Film Still.webp'],'40% 35%'),
 ('web','Web Design','Sites that work as hard as the people behind them.',['HBZ Media Website.webp','Jennings Hero.webp','Don Ruperto Homepage.webp','Chris McLernon Website.webp'],'50% 0%'),
 ('design','Design & Print','Print that represents your brand at its best.',['Don Ruperto Catalog Cover.webp','hbz-collections-spread.webp','hbz-business-card-front.webp','HBZ Media Business Card Back.webp'],'50% 50%'),
 ('content','Copy & Content','Words that do the work for you.',['Home Office Content.webp'],'50% 50%'),
 ('strategy','Strategy & Systems','The thinking behind the work that works.',['Helping Zach.webp'],'50% 30%'),
 ('privacy','Privacy','Privacy, in plain language.',['product-photography.webp'],'50% 50%'),
 ('accessibility','Accessibility','Built to work for everyone.',['Amanda Studio SEM.webp'],'50% 40%'),
]
TPL = open('template.html').read()
for slug,label,h,imgs,pos in PAGES:
    if len(imgs)==1:
        art = f'<div class="photo"><img src="/Images/{html.escape(imgs[0])}" style="object-position:{pos}"></div>'
    else:
        art = '<div class="mosaic">'+''.join(f'<div><img src="/Images/{html.escape(i)}" style="object-position:{pos}"></div>' for i in imgs)+'</div>'
    size = 64 if len(h)<=34 else 56 if len(h)<=46 else 50
    out = TPL.replace('{{LABEL}}',html.escape(label)).replace('{{H}}',html.escape(h)).replace('{{ART}}',art).replace('{{SIZE}}',str(size)).replace('{{MODE}}','mosaic' if len(imgs)>1 else 'photo')
    open(f'{slug}.html','w').write(out)
json.dump([p[0] for p in PAGES],open('slugs.json','w'))
print(len(PAGES),'cards')
