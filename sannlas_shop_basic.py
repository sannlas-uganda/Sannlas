from flask import Blueprint, current_app

basic_bp = Blueprint('basic_bp', __name__)

@basic_bp.route('/shop-basic/<path:slug>')
def shop_basic_page(slug):
    # Copy of Trial shop page: owner view + buyer view
    html = current_app.view_functions['shops_bp.shop_page_slug'](slug)

    basic_design = """
<style>
/* ===== BASIC SHOP DESIGN ===== */
body{background:#f3f7ff !important}
#basicBanner{height:auto !important;min-height:230px}
#basicBanner .shop-profile-header{background:transparent !important;box-shadow:none !important;padding:14px 0 0 !important}
#basicBanner .shop-name,#basicBanner .stat b,#basicBanner .stat span,#basicBanner .shop-handle,#basicBanner .shop-bio{color:#fff !important}
#basicBanner .avatar-ring{margin-top:0 !important}
#basicBanner .shop-profile-header{max-width:none !important;width:100% !important;margin:0 !important}
#basicBanner .shop-profile-header *{background:transparent !important;backdrop-filter:none !important;-webkit-backdrop-filter:none !important;box-shadow:none !important;border:none !important}
#basicBadge span{background:#fff !important;color:#003db3 !important}
#basicBanner{overflow:visible !important}
#basicBanner .shop-profile-header{height:auto !important;min-height:0 !important;overflow:visible !important}
#basicBanner .shop-profile-header *{position:static !important;transform:none !important}
.shop-profile-header{background:#fff !important;text-align:left !important;align-items:flex-start !important;padding:0 16px 14px !important}
.avatar-ring{background:linear-gradient(135deg,#0066ff,#003db3) !important;margin-top:-46px !important;position:relative;z-index:2}
.shop-name{color:#111827 !important}
.verified-badge{background:#0095ff !important}
.btn{background:#0066ff !important;color:#fff !important;border-radius:10px !important}
.card{border:1px solid #dbeafe !important;border-radius:14px !important;background:#fff !important}
.price{color:#0066ff !important;font-weight:900}
.tab-row{background:#fff !important}
.tab-row button.active{color:#0066ff !important;border-bottom:3px solid #0066ff !important}
#ownerTools{background:#dbeafe !important;border:2px solid #0066ff}
#ownerManage{border:2px solid #0066ff !important}
#followShopBtn{background:#0066ff !important;color:#fff !important}
#productsGrid,.products-grid,.grid{display:grid !important;grid-template-columns:repeat(2,1fr) !important;gap:12px !important;padding:12px !important}
@media(min-width:900px){
  .shop-profile-header,#shopActions,.tab-row{max-width:1200px;margin:auto !important}
  #productsGrid,.products-grid,.grid{grid-template-columns:repeat(4,1fr) !important;max-width:1200px;margin:auto}
  #basicBanner{height:230px !important}
  #basicBanner h1{font-size:52px !important}
}
</style>
<script>
document.addEventListener('DOMContentLoaded', function(){
var bw=document.getElementById('shopBannerWrap'); if(bw) bw.remove();
  var h = document.querySelector('.shop-profile-header');
  if(h && !document.getElementById('basicBanner')){
    var b = document.createElement('div');
    b.id = 'basicBanner';
    b.style.cssText = 'height:150px;background:linear-gradient(100deg,#003db3 55%,#7dd3fc);color:#fff;padding:22px;border-radius:0 0 28px 0';
    b.innerHTML = '<h1 style="margin:0;font-size:34px;font-weight:900">SANNLAS</h1><div style="letter-spacing:6px;font-weight:800">BASIC SHOP</div><small>Quality You Can Trust. Delivered to You.</small><br><span style="background:#fff;color:#003db3;padding:3px 10px;border-radius:12px;font-size:11px;font-weight:800">KAMPALA • UGANDA</span>';
    h.before(b);
    b.appendChild(h);
  }
  var n = document.getElementById('shopNameBig');
  if(n && !document.getElementById('basicBadge')){
    var d = document.createElement('div');
    d.id = 'basicBadge';
    d.innerHTML = '<span style="background:#0066ff;color:#fff;padding:6px 14px;border-radius:8px;font-size:12px;font-weight:900">🛍️ BASIC SHOP</span><div style="color:#374151;margin-top:6px">📍 Official Store • Kampala, Uganda</div>';
    d.style.margin = '8px 0';
    n.after(d);
  }
  var t = document.querySelector('.tab-row');
  if(t && !document.getElementById('basicSearch')){
    var s = document.createElement('div');
    s.id = 'basicSearch';
    s.style.cssText = 'display:flex;gap:8px;padding:10px 12px;background:#fff;max-width:1200px;margin:auto';
    s.innerHTML = '<input id="basicSearchInput" placeholder="🔍 Search in this shop..." style="flex:1;padding:11px;border:1px solid #dbeafe;border-radius:10px"><select id="basicSort" style="padding:11px;border:1px solid #dbeafe;border-radius:10px"><option>Sort: Popular</option><option>Price: Low to High</option><option>Price: High to Low</option></select>';
    t.after(s);
    document.getElementById('basicSearchInput').oninput = function(){
      var q = this.value.toLowerCase();
      document.querySelectorAll('.card').forEach(function(c){
        c.style.display = c.innerText.toLowerCase().includes(q) ? '' : 'none';
      });
    };
  }
});
</script>
"""
    return html.replace('</body>', basic_design + '</body>')
