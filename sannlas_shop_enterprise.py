from flask import Blueprint, current_app

enterprise_bp = Blueprint('enterprise_bp', __name__)

@enterprise_bp.route('/shop-enterprise/<path:slug>')
def shop_enterprise_page(slug):
    html = current_app.view_functions['shops_bp.shop_page_slug'](slug)
    design = """
<style>
body{background:#ecfdf5 !important}
.avatar-ring{background:linear-gradient(135deg,#059669,#064e3b) !important}
.verified-badge{background:#059669 !important}
.btn{background:#059669 !important;color:#fff !important}
.card{border:1px solid #a7f3d0 !important}
.tab-row button.active{color:#059669 !important;border-bottom:3px solid #059669 !important}
#ownerTools{background:#d1fae5 !important;border:2px solid #059669}
#ownerManage{border:2px solid #059669 !important}
#followShopBtn{background:#059669 !important;color:#fff !important}
</style>
<script>
document.addEventListener('DOMContentLoaded', function(){
  var n=document.getElementById('shopNameBig');
  if(n && !document.getElementById('enterpriseBadge')){
    var b=document.createElement('div'); b.id='enterpriseBadge';
    b.innerHTML='<span style="background:#064e3b;color:#a7f3d0;padding:6px 16px;border-radius:20px;font-size:12px;font-weight:900">🏢 ENTERPRISE SHOP</span>';
    b.style.margin='8px 0'; n.after(b);
  }
  var a=document.getElementById('shopActions');
  if(a && !document.getElementById('enterpriseCards')){
    var d=document.createElement('div'); d.id='enterpriseCards';
    d.style.cssText='display:flex;gap:8px;margin:10px 16px';
    d.innerHTML='<div style="flex:1;background:#064e3b;color:#fff;padding:10px;border-radius:12px;text-align:center"><b>♾️ Unlimited</b><br><small>Products</small></div><div style="flex:1;background:#fff;border:2px solid #059669;color:#064e3b;padding:10px;border-radius:12px;text-align:center"><b>🧑‍💼 Manager</b><br><small>Dedicated</small></div><div style="flex:1;background:#fff;border:2px solid #059669;color:#064e3b;padding:10px;border-radius:12px;text-align:center"><b>🎨 Branding</b><br><small>Custom</small></div>';
    a.after(d);
  }
});
</script>
"""
    return html.replace('</body>', design + '</body>')
