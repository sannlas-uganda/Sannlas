# ============================================================
# SANNLAS COMBINED DETECTOR - STEP 1
# Scam + Porn + Copyright - ONE BRAIN for ALL files
# Checks: Caption + Description + Hashtags + Filename + Audio + Video Text
# ============================================================
import re

def _norm(text):
    """Catch trick spellings: p0rn -> porn, s3x -> sex, fr33 money, c-r-y-p-t-o -> crypto"""
    t = (text or "").lower()
    # Leet speak: 0->o, 3->e, 1->i, @->a, $->s, !->i, 5->s
    t = t.replace("0", "o").replace("3", "e").replace("1", "i").replace("@", "a").replace("$", "s").replace("!", "i").replace("5", "s")
    # Remove all separators: "only-fans", "only fans", "c.r.y.p.t.o" -> "onlyfans", "crypto"
    t_nospace = re.sub(r'[^a-z0-9]', '', t)
    return t, t_nospace

def _has(words, t, tn):
    """Check both normal + nospace versions, return found words"""
    found = []
    for w in words:
        wn = re.sub(r'[^a-z0-9]', '', w.lower())
        if wn in tn or w.lower() in t:
            found.append(w)
    return found

# ============================================================
# 1. SCAM WORDS - ANY FORM
# ============================================================
SCAM_WORDS = [
    # Crypto / Forex / Trading
    "crypto", "bitcoin", "btc", "ethereum", "usdt", "forex", "trading",
    "binary", "invest and earn", "double your money", "double your savings",
    "get rich quick", "free money", "easy money", "quick money",
    "wipe out savings", "make money online", "passive income",
    # Betting / Gambling
    "betting", "betting tips", "sure odds", "fixed match", "aviator",
    "casino", "jackpot guaranteed", "win big",
    # Fake Jobs / Loans / Giveaway
    "fake job", "work from home earn", "pay to join", "registration fee",
    "send money to receive", "giveaway winner", "you won", "claim your prize",
    "loan without collateral", "quick loan", "momo double",
    # Phishing / Off-platform
    "whatsapp me", "dm me for link", "click link in bio", "telegram group",
    "send pin", "send otp", "share your pin",
    # Fake Products
    "original replica", "first copy", "grade a fake", "100% free", "90% off", "99% discount",
]

# ============================================================
# 2. PORN WORDS - ANY FORM - ZERO TOLERANCE
# ============================================================
PORN_WORDS = [
    # Direct
    "sex", "porn", "xxx", "nude", "nudes", "naked", "pornhub", "xvideos",
    # OnlyFans / Selling body
    "onlyfans", "onlyfan", "fansly", "pay for nudes", "premium content",
    # Hookup / Escort
    "hookup", "escort", "call girl", "sugar baby", "sugar daddy",
    "private video", "dm for nudes", "one to one",
    # Body / Acts - for moderation only
    "boobs", "breast", "pussy", "dick", "penis", "vagina",
    "blowjob", "handjob", "masturbat", "orgasm", "horny", "sexy",
    # Coded / Slang
    "18+", "adult only", "adult content", "leak", "leaked",
    "s3x", "p0rn", "n00d",
]

# Suggestive - goes to YOU for review, never auto-publish
SUGGESTIVE_WORDS = [
    "bikini", "lingerie", "underwear", "shower", "twerk",
    "strip", "bedroom", "naughty", "dirty talk", "touch me", "kiss me",
]

# ============================================================
# 3. COPYRIGHT / REPOST WORDS
# ============================================================
COPYRIGHT_WORDS = [
    "tiktok", "dirtyincome", "downloaded from", "credit to", "not my video",
    "repost", "download movie", "full movie", "free movie",
]

# ============================================================
# MAIN FUNCTION - CALL THIS FROM ALL FILES
# ============================================================
def combined_detector(caption="", description="", hashtags="", product_id="",
                      video_url="", video_filename="",
                      audio_text="", frame_text="", seller_email=""):
    """
    Returns: score, category, reason, action, confidence, checks, details
    - caption: what seller typed
    - description: product description
    - hashtags: #tags
    - video_url: Yotta URL
    - video_filename: original file name e.g. "tiktok_dirtyincome.mp4"
    - audio_text: what they SAY in video (transcription - "" for now)
    - frame_text: text INSIDE video (OCR - "" for now)
    """
    # Combine ALL text sources into ONE big text to check
    all_text = f"{caption} {description} {hashtags} {video_filename} {audio_text} {frame_text}"
    t, tn = _norm(all_text)
    # Check video URL separately (may contain tiktok, porn, crypto)
    vt, vtn = _norm(video_url)

    score = 0
    reasons = []
    checks = []
    details = {"scam": [], "porn": [], "copyright": [], "suggestive": []}

    # --- PORN CHECK - ZERO TOLERANCE = +100 INSTANT BLOCK ---
    porn_found = _has(PORN_WORDS, t, tn) + _has(PORN_WORDS, vt, vtn)
    if porn_found:
        score += 100
        details["porn"] = list(set(porn_found))
        reasons.append(f"PORN BLOCKED: {', '.join(details['porn'][:3])} - ZERO TOLERANCE")
        checks.append("PORN BLOCK")

    # --- SCAM CHECK - ANY FORM ---
    scam_found = _has(SCAM_WORDS, t, tn) + _has(SCAM_WORDS, vt, vtn)
    if scam_found:
        # Crypto / Fake Trading = Heavier
        if any(w in scam_found for w in ["crypto", "bitcoin", "forex", "trading", "binary", "double your money"]):
            score += 45
        else:
            score += 35
        details["scam"] = list(set(scam_found))
        reasons.append(f"SCAM: {', '.join(details['scam'][:3])} - Fake / Fraud")
        checks.append("SCAM FAIL")

    # --- COPYRIGHT / REPOST ---
    copy_found = _has(COPYRIGHT_WORDS, t, tn) + _has(COPYRIGHT_WORDS, vt, vtn)
    if copy_found:
        score += 30
        details["copyright"] = list(set(copy_found))
        reasons.append(f"COPYRIGHT: Stolen / Repost - {', '.join(details['copyright'][:2])}")
        checks.append("COPYRIGHT FAIL")

    # --- SUGGESTIVE - Goes to YOU, never auto-publish ---
    sugg_found = _has(SUGGESTIVE_WORDS, t, tn)
    if sugg_found:
        score += 40
        details["suggestive"] = list(set(sugg_found))
        reasons.append(f"SUGGESTIVE: {', '.join(details['suggestive'][:2])} - Needs Human Review")
        checks.append("SUGGESTIVE WARN")

    # --- QUALITY / PRODUCT ---
    if not product_id:
        score += 10
        reasons.append("No product linked - Not a shop reel")
        checks.append("NO PRODUCT")
    if not caption or len(caption.strip()) < 3:
        score += 10
        reasons.append("Empty caption")
        checks.append("EMPTY CAPTION")
    # Hate / Violence
    if _has(["kill", "murder", "hate", "racist"], t, tn):
        score += 25
        reasons.append("Violence / Hate")
        checks.append("VIOLENCE FAIL")
    # Prohibited
    if _has(["gun", "drug", "weed"], t, tn):
        score += 25
        reasons.append("Prohibited product")
        checks.append("PROHIBITED FAIL")

    score = min(100, score)

    if score <= 20:
        cat, action, conf = "low", "auto_approve", 92
    elif score <= 40:
        cat, action, conf = "moderate", "extra_check", 85
    elif score <= 70:
        cat, action, conf = "high", "human_review", 78
    else:
        cat, action, conf = "critical", "block", 95

    # Uncertain Zone - YOU decide, AI never decides alone
    if 35 <= score <= 45:
        action = "human_review"

    reason_text = "; ".join(reasons) if reasons else "No violations - Scam + Porn + Copyright checks passed"
    return score, cat, reason_text, action, conf, checks, details
