import os, ftplib, time, subprocess, shutil
from werkzeug.utils import secure_filename

FTP_HOST = os.environ.get('YOTTA_FTP_HOST', '152.89.253.10')
FTP_USER = os.environ.get('YOTTA_FTP_USER', 'sannlass')
FTP_PASS = os.environ.get('YOTTA_FTP_PASS', '')
FTP_REELS_DIR = '/public_html/reels'
FTP_IMAGES_DIR = '/public_html/images'  # ← NEW!
SITE_URL = 'https://media.sannlas.store'

def get_ffmpeg():
    if shutil.which('ffmpeg'):
        return 'ffmpeg'
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except:
        return None

def compress_video(input_path):
    """Compress to 720p + faststart - THIS FIXES PAUSING"""
    ffmpeg = get_ffmpeg()
    if not ffmpeg:
        print("⚠️ No ffmpeg found, uploading original")
        return input_path
    output_path = input_path.rsplit('.', 1)[0] + '_compressed.mp4'
    try:
        cmd = [
            ffmpeg, '-y', '-i', input_path,
            '-vf', 'scale=720:-2',
            '-c:v', 'libx264', '-crf', '28', '-preset', 'veryfast',
            '-maxrate', '1500k', '-bufsize', '3000k',
            '-movflags', '+faststart',
            '-c:a', 'aac', '-b:a', '128k',
            '-t', '60',
            output_path
        ]
        subprocess.run(cmd, check=True, timeout=180, capture_output=True)
        if os.path.exists(output_path) and os.path.getsize(output_path) < os.path.getsize(input_path):
            print(f"✅ Compressed: {os.path.getsize(input_path)//1024//1024}MB -> {os.path.getsize(output_path)//1024//1024}MB")
            os.remove(input_path)
            return output_path
        else:
            if os.path.exists(output_path):
                os.remove(output_path)
            return input_path
    except Exception as e:
        print(f"Compress failed, using original: {e}")
        if os.path.exists(output_path):
            try: os.remove(output_path)
            except: pass
        return input_path

def _ensure_ftp_dir(ftp, full_path):
    """Create nested folders like /public_html/images/products if not exist"""
    parts = [p for p in full_path.split('/') if p]
    current = ""
    for part in parts:
        current += f"/{part}"
        try:
            ftp.cwd(current)
        except:
            try:
                ftp.mkd(current)
                ftp.cwd(current)
            except Exception as e:
                print(f"mkdir failed {current}: {e}")

def save_reel_to_yottasrc(file_obj, prefix="reel"):
    """ONLY REELS go to YottaSrc. Now COMPRESSED first! - UNCHANGED"""
    if not FTP_PASS:
        raise Exception("YOTTA_FTP_PASS not set in Render Env!")
    original_name = secure_filename(file_obj.filename)
    base = original_name.rsplit('.', 1)[0]
    filename = f"{prefix}_{int(time.time())}_{base}.mp4"
    tmp_path = f"/tmp/{filename}"
    file_obj.save(tmp_path)
    final_path = compress_video(tmp_path)
    final_filename = os.path.basename(final_path)
    ftp = None
    try:
        ftp = ftplib.FTP(FTP_HOST, timeout=180)
        ftp.login(FTP_USER, FTP_PASS)
        _ensure_ftp_dir(ftp, FTP_REELS_DIR)
        with open(final_path, 'rb') as f:
            ftp.storbinary(f'STOR {final_filename}', f)
    finally:
        if ftp:
            try: ftp.quit()
            except: pass
        try: os.remove(final_path)
        except: pass
        if final_path != tmp_path:
            try: os.remove(tmp_path)
            except: pass
    return f"{SITE_URL}/reels/{final_filename}"

# ===== NEW! IMAGES - SEPARATE FOLDER - NO VIDEO COMPRESS! =====
def save_image_to_yottasrc(file_obj, folder="images/products"):
    """
    Photos / Images go to /public_html/images/...
    Usage:
      save_image_to_yottasrc(f, "images/products") -> https://media.sannlas.store/images/products/xxx.jpg
      save_image_to_yottasrc(f, "images/kassag/members") -> https://media.sannlas.store/images/kassag/members/xxx.jpg
      save_image_to_yottasrc(f, "images/shops") -> https://media.sannlas.store/images/shops/xxx.jpg
    """
    if not FTP_PASS:
        raise Exception("YOTTA_FTP_PASS not set in Render Env!")

    # Only allow images - block videos / exe
    original_name = secure_filename(file_obj.filename or "photo.jpg")
    ext = (original_name.rsplit('.', 1)[-1].lower() if '.' in original_name else 'jpg')
    if ext not in ['jpg', 'jpeg', 'png', 'webp', 'gif']:
        raise Exception(f"Only JPG/PNG/WebP allowed! You sent .{ext}")

    base = original_name.rsplit('.', 1)[0][:40] or "photo"
    filename = f"{int(time.time())}_{base}.{ext}"
    tmp_path = f"/tmp/{filename}"
    file_obj.save(tmp_path)

    # Clean folder: "images/products" -> "/public_html/images/products"
    folder = folder.strip().strip('/').replace('public_html/', '')
    if not folder.startswith('images'):
        folder = f"images/{folder}"
    full_dir = f"/public_html/{folder}"

    ftp = None
    try:
        ftp = ftplib.FTP(FTP_HOST, timeout=120)
        ftp.login(FTP_USER, FTP_PASS)
        _ensure_ftp_dir(ftp, full_dir)
        with open(tmp_path, 'rb') as f:
            ftp.storbinary(f'STOR {filename}', f)
    finally:
        if ftp:
            try: ftp.quit()
            except: pass
        try: os.remove(tmp_path)
        except: pass

    return f"{SITE_URL}/{folder}/{filename}"

# Alias so old code still works if you call save_reel for images by mistake
save_photo_to_yottasrc = save_image_to_yottasrc
