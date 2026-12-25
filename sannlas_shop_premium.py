from flask import Blueprint, current_app

premium_bp = Blueprint('premium_bp', __name__)

@premium_bp.route('/shop-premium/<path:slug>')
def shop_premium_page(slug):
    html = current_app.view_functions['shops_bp.shop_page_slug'](slug)
    design = """
<style>
body{background:#111827 !important}
.shop-profile-header{background:#111827 !important;color:#fff}
.shop-name,.stat b{color:#FFCC02 !important}
.shop-handle,.shop-bio,.stat span{color:#d1d5db !important}
.avatar-ring{background:linear-gradient(135deg,#FFCC02,#b45309) !important}
.verified-badge{background:#FFCC02 !important;color:#000 !important}
.btn{background:#000 !important;color:#FFCC02 !important;border:1px solid #FFCC02}
.card{border:1px solid #FFCC02 !important;background:#1f2937 !important;color:#fff}
.card h4,.price{color:#fff !important}
.tab-row{background:#111827}
.tab-row button.active{color:#FFCC02 !important;border-bottom:3px solid #FFCC02 !important}
#ownerTools{background:#FFCC02 !important;border:2px solid #b45309}
#ownerManage{border:2px solid #FFCC02 !important}
#followShopBtn{background:#FFCC02 !important;color:#000 !important}
</style>
<script>
document.addEventListener('DOMContentLoaded', function(){
  var n=document.getElementById('shopNameBig');
  if(n && !document.getElementById('premiumBadge')){
    var b=document.createElement('div'); b.id='premiumBadge';
    b.innerHTML='<span style="background:linear-gradient(135deg,#FFCC02,#b45309);color:#000;padding:6px 16px;border-radius:20px;font-size:12px;font-weight:900">👑 PREMIUM SHOP</span>';
    b.style.margin='8px 0'; n.after(b);
  }
  var a=document.getElementById('shopActions');
  if(a && !document.getElementById('premiumCards')){
    var d=document.createElement('div'); d.id='premiumCards';
    d.style.cssText='display:flex;gap:8px;margin:10px 16px';
    d.innerHTML='<div style="flex:1;background:#FFCC02;color:#000;padding:10px;border-radius:12px;text-align:center"><b>⭐ Priority</b><br><small>Top Listing</small></div><div style="flex:1;background:#000;border:2px solid #FFCC02;color:#FFCC02;padding:10px;border-radius:12px;text-align:center"><b>📈 Analytics</b><br><small>Advanced</small></div><div style="flex:1;background:#000;border:2px solid #FFCC02;color:#FFCC02;padding:10px;border-radius:12px;text-align:center"><b>👑 VIP</b><br><small>Support</small></div>';
    a.after(d);
  }
});
</script>
"""
    return html.replace('</body>', design + '</body>')
