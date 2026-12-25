from flask import Blueprint, current_app

business_bp = Blueprint('business_bp', __name__)

@business_bp.route('/shop-business/<path:slug>')
def shop_business_page(slug):
    html = current_app.view_functions['shops_bp.shop_page_slug'](slug)
    design = """
<style>
body{background:#faf5ff !important}
.avatar-ring{background:linear-gradient(135deg,#7c3aed,#db2777) !important}
.verified-badge{background:#7c3aed !important}
.btn{background:#7c3aed !important;color:#fff !important}
.card{border:1px solid #ddd6fe !important}
.tab-row button.active{color:#7c3aed !important;border-bottom:3px solid #7c3aed !important}
#ownerTools{background:#ede9fe !important;border:2px solid #7c3aed}
#ownerManage{border:2px solid #7c3aed !important}
#followShopBtn{background:#7c3aed !important;color:#fff !important}
</style>
<script>
document.addEventListener('DOMContentLoaded', function(){
  var n=document.getElementById('shopNameBig');
  if(n && !document.getElementById('businessBadge')){
    var b=document.createElement('div'); b.id='businessBadge';
    b.innerHTML='<span style="background:#7c3aed;color:#fff;padding:5px 14px;border-radius:20px;font-size:12px;font-weight:900">💼 BUSINESS SHOP</span>';
    b.style.margin='8px 0'; n.after(b);
  }
  var a=document.getElementById('shopActions');
  if(a && !document.getElementById('businessAnalytics')){
    var d=document.createElement('div'); d.id='businessAnalytics';
    d.style.cssText='display:flex;gap:8px;margin:10px 16px';
    d.innerHTML='<div style="flex:1;background:#7c3aed;color:#fff;padding:10px;border-radius:12px;text-align:center"><b>📊 Analytics</b><br><small>Sales • Orders</small></div><div style="flex:1;background:#fff;border:2px solid #7c3aed;color:#7c3aed;padding:10px;border-radius:12px;text-align:center"><b>🔥 Promotions</b><br><small>Featured • Sale</small></div><div style="flex:1;background:#fff;border:2px solid #7c3aed;color:#7c3aed;padding:10px;border-radius:12px;text-align:center"><b>👁️ Visibility</b><br><small>More Reach</small></div>';
    a.after(d);
  }
});
</script>
"""
    return html.replace('</body>', design + '</body>')
