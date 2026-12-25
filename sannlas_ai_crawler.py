# sannlas_ai_crawler.py - ADMIN LOCKED, LIVE SEARCH FOR PRODUCTS
from flask import Blueprint, request, jsonify, session
import os, json

crawler_bp = Blueprint('crawler', __name__)

@crawler_bp.before_request
def require_admin():
    if not session.get('is_admin'):
        return jsonify({'success': False, 'message': 'Admin login required'}), 401

DATABASE_URL = os.environ.get('DATABASE_URL')
if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

def get_conn():
    if not DATABASE_URL:
        return None
    try:
        import psycopg
        return psycopg.connect(DATABASE_URL, sslmode='require', connect_timeout=8)
    except Exception:
        try:
            import psycopg2
            return psycopg2.connect(DATABASE_URL, sslmode='require', connect_timeout=8)
        except Exception:
            return None

def load_knowledge():
    conn = get_conn()
    if not conn:
        return []
    try:
        cur = conn.cursor()
        cur.execute("SELECT data FROM kv_store WHERE key='ai_knowledge.json' LIMIT 1")
        row = cur.fetchone()
        cur.close()
        conn.close()
        if not row:
            return []
        d = row[0]
        if isinstance(d, str):
            d = json.loads(d)
        return d if isinstance(d, list) else []
    except Exception:
        try:
            conn.close()
        except Exception:
            pass
        return []

def save_knowledge(data_list):
    conn = get_conn()
    if not conn:
        return False
    try:
        cur = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS kv_store (key TEXT PRIMARY KEY, data JSONB)")
        cur.execute(
            "INSERT INTO kv_store (key, data) VALUES (%s, %s) "
            "ON CONFLICT (key) DO UPDATE SET data = EXCLUDED.data",
            ('ai_knowledge.json', json.dumps(data_list))
        )
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"Save error {e}")
        try:
            conn.close()
        except Exception:
            pass
        return False

def backup_knowledge(data_list):
    conn = get_conn()
    if not conn:
        return False
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO kv_store (key, data) VALUES (%s, %s) "
            "ON CONFLICT (key) DO UPDATE SET data = EXCLUDED.data",
            ('ai_knowledge_backup.json', json.dumps(data_list))
        )
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"Backup error {e}")
        try:
            conn.close()
        except Exception:
            pass
        return False

@crawler_bp.route('/api/admin/crawl/auto', methods=['GET'])
def auto_crawl():
    try:
        all_qa = load_knowledge()
        default_qa = [
            {"question": "What is Sannlas?", "answer": "Sannlas is Uganda's marketplace. Buy and sell products from shops around Uganda. Tell me what you are looking for.", "category": "general", "keywords": ["what", "sannlas"]},
            {"question": "How to buy on Sannlas?", "answer": "Search for a product, tap it, add it to cart, then checkout. Payment and delivery options are shown at checkout.", "category": "buying", "keywords": ["how", "buy"]},
            {"question": "How to sell on Sannlas?", "answer": "Tap SELL, upload a clear photo, add name, price and location, then post. Check the Sell page for the current package.", "category": "selling", "keywords": ["how", "sell"]},
            {"question": "What payment methods does Sannlas accept?", "answer": "MTN Mobile Money, Airtel Money, and Cash on Delivery where the seller offers it.", "category": "payment", "keywords": ["payment", "mtn", "airtel"]},
            {"question": "How long does delivery take?", "answer": "Delivery time and fee depend on the seller and your location. Confirm with the seller before paying.", "category": "delivery", "keywords": ["delivery", "time"]},
            {"question": "What are Sannlas coins?", "answer": "Coins are rewards used for features like boosting products. Check your coin balance in your account.", "category": "coins", "keywords": ["coins", "coin"]},
            {"question": "How to contact seller?", "answer": "Open the product or shop page and tap Contact or Call.", "category": "general", "keywords": ["contact", "seller"]},
            {"question": "Can I return product?", "answer": "Contact the seller immediately if the product is not as described, and keep your order details.", "category": "general", "keywords": ["return", "refund"]},
            {"question": "How to create shop?", "answer": "Post a product to create your shop, then add your shop logo and description.", "category": "shops", "keywords": ["create", "shop"]},
            {"question": "Is Sannlas safe?", "answer": "Check the shop and product details, confirm delivery with the seller, and use Cash on Delivery where available.", "category": "general", "keywords": ["safe", "secure"]},
            {"question": "How to track order?", "answer": "Check your notifications and confirm delivery time directly with the seller.", "category": "delivery", "keywords": ["track", "order"]},
        ]
        by_question = {str(k.get('question', '')).lower(): k for k in all_qa}
        next_id = max([int(k.get('id', 0) or 0) for k in all_qa], default=0) + 1
        added = 0
        for qa in default_qa:
            old = by_question.get(qa['question'].lower())
            if old:
                old.update(qa)
                old['source'] = 'default'
            else:
                qa['id'] = next_id
                qa['source'] = 'default'
                next_id += 1
                all_qa.append(qa)
                added += 1
        backup_knowledge(all_qa)
        save_knowledge(all_qa)
        return jsonify({'success': True, 'total_qa': len(all_qa), 'new_added': added, 'message': f'Loaded {len(all_qa)} Q&A, {added} new'})
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@crawler_bp.route('/api/admin/crawl/products', methods=['POST'])
def crawl_products():
    # Cleanup old stale auto Q&A, backup first
    all_qa = load_knowledge()
    stale_sources = {'products table auto', 'daily auto', 'shops auto'}
    kept = [k for k in all_qa if str(k.get('source', '')).lower() not in stale_sources and str(k.get('category', '')).lower() != 'products']
    removed = len(all_qa) - len(kept)
    if removed:
        if not backup_knowledge(all_qa):
            return jsonify({'success': False, 'message': 'Backup failed, nothing deleted'}), 500
        save_knowledge(kept)
    return jsonify({'success': True, 'new_added': -removed, 'removed': removed, 'total_qa': len(kept), 'message': f'Removed {removed} stale Q&A'})

@crawler_bp.route('/api/admin/crawl/shops', methods=['POST'])
def crawl_shops():
    return jsonify({'success': True, 'new_added': 0, 'total_qa': len(load_knowledge()), 'message': 'Disabled - live shop search used'})

@crawler_bp.route('/api/admin/crawl', methods=['POST'])
def crawl_website():
    return jsonify({'success': True, 'new_added': 0, 'total_qa': len(load_knowledge()), 'message': 'Website crawl disabled'})
