from flask import Blueprint, current_app

basic_bp = Blueprint('basic_bp', __name__)

@basic_bp.route('/shop-basic/<path:slug>')
def shop_basic_page(slug):
    # Copy of Trial shop page: owner view + buyer view
    html = current_app.view_functions['shops_bp.shop_page_slug'](slug)

    basic_design = """
<style>
/* ===== BASIC SHOP DESIGN ===== */
body{background:#eff6ff !important}
.avatar-ring{background:linear-gradient(135deg,#2563eb,#06b6d4) !important}
.verified-badge{background:#2563eb !important}
.btn{background:#2563eb !important;color:#fff !important}
.card{border:1px solid #bfdbfe !important}
.tab-row button.active{color:#2563eb !important;border-bottom:3px solid #2563eb !important}
#ownerTools{background:#dbeafe !important;border:2px solid #2563eb}
#ownerManage{border:2px solid #2563eb !important}
#followShopBtn{background:#2563eb !important;color:#fff !important}
</style>
<script>
document.addEventListener('DOMContentLoaded', function(){
  var n = document.getElementById('shopNameBig');
  if(n && !document.getElementById('basicBadge')){
    var b = document.createElement('div');
    b.id = 'basicBadge';
    b.innerHTML = '<span style="background:#2563eb;color:#fff;padding:5px 14px;border-radius:20px;font-size:12px;font-weight:900">⭐ BASIC SHOP</span>';
    b.style.margin = '8px 0';
    n.after(b);
  }
});
</script>
"""
    return html.replace('</body>', basic_design + '</body>')
