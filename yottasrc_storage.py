import os, ftplib, time, subprocess, shutil
from werkzeug.utils import secure_filename

FTP_HOST = os.environ.get('YOTTA_FTP_HOST', '152.89.253.10')
FTP_USER = os.environ.get('YOTTA_FTP_USER', 'sannlass')
FTP_PASS = os.environ.get('YOTTA_FTP_PASS', '')
FTP_REELS_DIR = '/public_html/reels'
FTP_IMAGES_DIR = '/public_html/images'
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
    # FIX: Skip compress if already small - upload directly, FAST!
    try:
        size_mb = os.path.getsize(input_path) / 1024 / 1024
        print(f"Video size: {size_mb:.1f}MB - checking if compress needed")
        if size_mb < 12:
            print(f"✅ Small video ({size_mb:.1f}MB) - SKIPPING ffmpeg, uploading original FAST!")
            return input_path
    except:
        pass
    ffmpeg = get_ffmpeg()
    if not ffmpeg:
        print("⚠️ No ffmpeg, uploading original")
        return input_path
    output_path = input_path.rsplit('.', 1)[0] + '_compressed.mp4'
    try:
        cmd = [
            ffmpeg, '-y', '-i', input_path,
            '-vf', 'scale=720:-2',
            '-c:v', 'libx264', '-crf', '30', '-preset', 'ultrafast', # FIX: ultrafast not veryfast!
            '-movflags', '+faststart',
            '-c:a', 'aac', '-b:a', '96k',
            '-t', '60',
            output_path
        ]
        # FIX: 25 sec max, not 180! If it takes longer, use original!
        subprocess.run(cmd, check=True, timeout=25, capture_output=True)
        if os.path.exists(output_path) and os.path.getsize(output_path) < os.path.getsize(input_path):
            print(f"✅ Compressed!")
            os.remove(input_path)
            return output_path
        else:
            if os.path.exists(output_path):
                os.remove(output_path)
            return input_path
    except Exception as e:
        print(f"Compress skipped (too slow), using original: {e}")
        if os.path.exists(output_path):
            try: os.remove(output_path)
            except: pass
        return input_path

def _ensure_ftp_dir(ftp, full_path):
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
    if not FTP_PASS:
        raise Exception("YOTTA_FTP_PASS not set in Render Env!")
    original_name = secure_filename(file_obj.filename)
    base = original_name.rsplit('.', 1)[0]
    filename = f"{prefix}_{int(time.time())}_{base}.mp4"
    tmp_path = f"/tmp/{filename}"
    file_obj.save(tmp_path)
    final_path = compress_video(tmp_path) # Now FAST - skips if <12MB
    final_filename = os.path.basename(final_path)
    ftp = None
    try:
        ftp = ftplib.FTP(FTP_HOST, timeout=60) # FIX: 60 not 180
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

def save_image_to_yottasrc(file_obj, folder="images/products"):
    if not FTP_PASS:
        raise Exception("YOTTA_FTP_PASS not set in Render Env!")
    original_name = secure_filename(file_obj.filename or "photo.jpg")
    ext = (original_name.rsplit('.', 1)[-1].lower() if '.' in original_name else 'jpg')
    if ext not in ['jpg', 'jpeg', 'png', 'webp', 'gif']:
        raise Exception(f"Only JPG/PNG/WebP allowed! You sent .{ext}")
    base = original_name.rsplit('.', 1)[0][:40] or "photo"
    filename = f"{int(time.time())}_{base}.{ext}"
    tmp_path = f"/tmp/{filename}"
    file_obj.save(tmp_path)
    folder = folder.strip().strip('/').replace('public_html/', '')
    if not folder.startswith('images'):
        folder = f"images/{folder}"
    full_dir = f"/public_html/{folder}"
    ftp = None
    try:
        ftp = ftplib.FTP(FTP_HOST, timeout=60)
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

save_photo_to_yottasrc = save_image_to_yottasrc
