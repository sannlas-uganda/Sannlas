# seo.py - SANNLAS SEO - FIXED FOR GOOGLE
from flask import Response, request
import xml.sax.saxutils as sax

SEO_PAGES = {
    "/": {"title": "SANNLAS Uganda - #1 Reels Shopping App | Buy, Sell & Request Anything in Uganda", "desc": "Buy, sell and request anything in Kampala. Watch reels, buy watches, bags, shoes, phones, laptops. Post Wants and get offers."},
    "/reels": {"title": "Reels Shopping - Watch & Buy in Kampala | Sannlas Uganda", "desc": "Watch short reels and buy instantly in Uganda. Watches, bags, shoes, electronics, fashion."},
    "/shops": {"title": "Shops in Kampala - Buy from Verified Sellers | Sannlas", "desc": "Browse verified shops in Kampala. Buy watches, phones, shoes, bags, electronics."},
    "/wants": {"title": "Wants - Request Anything in Kampala | Sannlas Uganda", "desc": "Post a Want FREE in Kampala. Request watches, phones, shoes, furniture, anything."},
    "/sell": {"title": "Sell Online FREE in Uganda - Sell Anything | Sannlas", "desc": "Sell online FREE in Kampala. Upload product FREE, get buyers instantly."},
    "/upload": {"title": "Upload Reel - Sell on Sannlas | Sell in Kampala", "desc": "Upload a reel and sell instantly in Kampala. Free to upload."},
    "/transport": {"title": "Transport - Bus, Taxi, Boda in Kampala | Sannlas", "desc": "Book Bus, Taxi, Boda Boda in Kampala, Uganda. Cheap transport."},
    "/manufacturers": {"title": "Manufacturers in Uganda - Find Factories | Sannlas", "desc": "Find manufacturers and factories in Uganda. Buy direct from factory."},
    "/live": {"title": "Live Shopping in Kampala | Sannlas Live", "desc": "Watch live shopping in Uganda. Buy live, chat with sellers."},
    "/delivery": {"title": "Delivery Tracking in Kampala | Sannlas Delivery", "desc": "Track your delivery in Kampala, Uganda."},
    "/invite": {"title": "Invite & Earn - Earn Coins in Uganda | Sannlas", "desc": "Invite friends and earn coins in Uganda. Earn 1 coin per friend."},
    "/agency": {"title": "Agency - Earn 400 UGX Per Shop | Sannlas Uganda", "desc": "Become Sannlas Agency. Help shops join, earn 400 UGX per shop."},
    "/terms": {"title": "Terms - Sannlas Uganda", "desc": "Terms of Service for Sannlas Uganda."},
    "/privacy": {"title": "Privacy Policy - Sannlas Uganda", "desc": "Privacy Policy for Sannlas Uganda."},
    "/about": {"title": "What is SANNLAS? Uganda's #1 Reels Shopping App | Sannlas Uganda", "desc": "SANNLAS is Uganda's #1 Reels Shopping App in Kampala. Buy, sell, request anything, book transport, find manufacturers, go live, earn coins."},
    "/faq": {"title": "Sannlas FAQ - How to Buy, Sell & Request in Uganda | Sannlas", "desc": "How to buy, sell FREE, post Wants, book transport, earn coins on Sannlas Uganda. Frequently asked questions."},
}

def get_seo_for_path(path):
    # PRODUCT - Real name + price
    if path.startswith("/product/"):
        try:
            from sannlas_brain import get_live_products
            pid = path.replace("/product/", "").strip()
            for p in get_live_products(limit=2000):
                if str(p.get("id")) == str(pid) or str(p.get("product_id")) == str(pid):
                    name = p.get("name", "Product")
                    price = p.get("price", "")
                    loc = p.get("location", "Kampala")
                    return {"title": f"Buy {name} in {loc} - {price} UGX | SANNLAS Uganda", "desc": f"Buy {name} in {loc} at best price {price} UGX on SANNLAS Uganda. Fast delivery in Kampala.", "robots": "index, follow"}
        except: pass
        return {"title": "Sannlas - Buy in Kampala", "desc": "Buy in Kampala on Sannlas.", "robots": "index, follow"}
    # SHOP - FIXED: Real shop name!
    if path.startswith("/shop/"):
        try:
            from sannlas_brain import get_live_shops
            sid = path.replace("/shop/", "").strip()
            for s in get_live_shops(limit=1000):
                if str(s.get("id")) == str(sid) or str(s.get("shop_id")) == str(sid):
                    name = s.get("business") or s.get("name") or "Shop"
                    loc = s.get("location", "Kampala")
                    return {"title": f"{name} - Shop in {loc} | Sannlas Uganda", "desc": f"Buy from {name} in {loc} on Sannlas. Verified shop in Kampala.", "robots": "index, follow"}
        except: pass
        return {"title": "Shop in Kampala - Buy from This Seller | Sannlas", "desc": "Buy from this verified shop in Kampala.", "robots": "index, follow"}
    # BUY CATEGORY - e.g. /buy-phones-in-kampala
    if path.startswith("/buy-"):
        cat = path.replace("/buy-", "").replace("-in-kampala", "").replace("-", " ").title()
        return {"title": f"Buy {cat} in Kampala - Best Price | Sannlas", "desc": f"Buy {cat} in Kampala at best price on Sannlas. Verified sellers, fast delivery.", "robots": "index, follow"}
    seo = SEO_PAGES.get(path, SEO_PAGES["/"])
    return {"title": seo["title"], "desc": seo["desc"], "robots": "index, follow"}

def register_seo(app):
    @app.context_processor
    def inject_seo():
        seo = get_seo_for_path(request.path)
        return {"seo_title": seo["title"], "seo_desc": seo["desc"], "seo_robots": seo["robots"], "seo_keywords": "", "seo_canonical": f"https://sannlas.store{request.path}"}

    @app.route('/robots.txt')
    def robots_txt():
        return Response("User-agent: *\nAllow: /\nSitemap: https://sannlas.store/sitemap.xml\n", mimetype='text/plain')

    @app.route('/sitemap.xml')
    def sitemap_xml():
        from datetime import datetime
        today = datetime.now().strftime("%Y-%m-%d")
        xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        # ONLY pages that EXIST - use your real routes list
        real_pages = ["/", "/wants", "/invite", "/agency", "/about", "/faq", "/terms", "/privacy",
            "/shops", "/reels", "/sell", "/upload", "/transport", "/manufacturers",
            "/live", "/delivery", "/seller/broadcast","/products"
        ]
        for path in real_pages:
            seo = SEO_PAGES.get(path, SEO_PAGES["/"])
            loc = f"https://sannlas.store{path}" if path != "/" else "https://sannlas.store/"
            xml += f'  <url><loc>{loc}</loc><lastmod>{today}</lastmod><priority>0.9</priority><changefreq>daily</changefreq></url>\n'
        try:
            from sannlas_brain import get_live_products, get_live_shops
            products = get_live_products(limit=2000)
            for p in products:
                pid = p.get("id") or p.get("product_id") or ""
                if pid:
                    xml += f'  <url><loc>https://sannlas.store/product/{sax.escape(str(pid))}</loc><lastmod>{today}</lastmod><priority>0.8</priority><changefreq>daily</changefreq></url>\n'
            shops = get_live_shops(limit=1000)
            for s in shops:
                sid = s.get("id") or s.get("shop_id") or ""
                if sid:
                    xml += f'  <url><loc>https://sannlas.store/shop/{sax.escape(str(sid))}</loc><lastmod>{today}</lastmod><priority>0.7</priority><changefreq>daily</changefreq></url>\n'
            for cat in ["phones", "shoes", "watches", "bags", "laptops", "furniture", "hair", "groceries", "clothes"]:
                xml += f'  <url><loc>https://sannlas.store/buy-{cat}-in-kampala</loc><lastmod>{today}</lastmod><priority>0.8</priority><changefreq>daily</changefreq></url>\n'
        except Exception as e:
            print(f"Sitemap brain error: {e}")
        xml += '</urlset>'
        return Response(xml, mimetype='application/xml')

    # FIX: Make ALL SEO pages return something, not 404!
    @app.route('/buy-<cat>-in-kampala')
    def buy_category(cat):
        from flask import render_template
        try:
            return render_template('category.html', category=cat, seo_title=f"Buy {cat.title()} in Kampala | Sannlas", seo_desc=f"Buy {cat} in Kampala")
        except:
            return f"<h1>Buy {cat.title()} in Kampala | Sannlas</h1><p>Browse {cat} from verified sellers in Kampala. <a href='/'>Back to Sannlas</a></p>"

    @app.route('/about')
    def about_page():
        from flask import render_template
        try: return render_template('about.html')
        except: return "<h1>What is SANNLAS?</h1><p>Uganda's #1 Reels Shopping App</p><a href='/'>Back</a>"
    @app.route('/faq')
    def faq_page():
        from flask import render_template
        try: return render_template('faq.html')
        except: return "<h1>FAQ</h1><p>How to buy, sell FREE on Sannlas</p><a href='/'>Back</a>"
    return app
