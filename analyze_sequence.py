import glob
import os
import cv2
import numpy as np
from PIL import Image, ImageOps, ImageDraw, ImageFont

WORK_DIR = "/Users/robgale/.gemini/antigravity/scratch/victoria-place-stitch"
os.makedirs(os.path.join(WORK_DIR, "debug"), exist_ok=True)


def load_downscaled(path, target_w=1000):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    w, h = im.size
    scale = target_w / w
    im_small = im.resize((target_w, int(round(h * scale))), Image.Resampling.LANCZOS)
    return cv2.cvtColor(np.array(im_small), cv2.COLOR_RGB2BGR)


def make_contact_sheet(paths, imgs, out_path, cols=4):
    h, w = imgs[0].shape[:2]
    thumb_w = 360
    thumb_h = int(round(h * (thumb_w / w)))
    rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * thumb_w, rows * (thumb_h + 30)), (30, 30, 30))
    draw = ImageDraw.Draw(sheet)
    for idx, (p, bgr) in enumerate(zip(paths, imgs)):
        r, c = divmod(idx, cols)
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        pil = Image.fromarray(rgb).resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        x0, y0 = c * thumb_w, r * (thumb_h + 30)
        sheet.paste(pil, (x0, y0))
        draw.text((x0 + 8, y0 + thumb_h + 6), f"{idx}: {os.path.basename(p)}", fill=(240, 240, 240))
    sheet.save(out_path, quality=88)


def analyze_side(name, folder):
    paths = sorted(glob.glob(os.path.join(folder, "*.jpeg")))
    print(f"\n================ {name} ({len(paths)} images) ================")
    imgs = [load_downscaled(p, 1000) for p in paths]
    make_contact_sheet(paths, imgs, os.path.join(WORK_DIR, "debug", f"{name}_contact.jpg"))

    sift = cv2.SIFT_create(nfeatures=4000)
    kps_list, des_list = [], []
    for im in imgs:
        gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        kp, des = sift.detectAndCompute(gray, None)
        kps_list.append(kp)
        des_list.append(des)

    bf = cv2.BFMatcher(cv2.NORM_L2)
    h, w = imgs[0].shape[:2]

    for i in range(len(paths) - 1):
        matches = bf.knnMatch(des_list[i], des_list[i + 1], k=2)
        good = [m for m, n in matches if m.distance < 0.72 * n.distance]
        if len(good) < 12:
            print(f"  {i:2d}->{i+1:2d} ({os.path.basename(paths[i])} -> {os.path.basename(paths[i+1])}): LOW MATCHES ({len(good)})")
            continue
        pts1 = np.float32([kps_list[i][m.queryIdx].pt for m in good])
        pts2 = np.float32([kps_list[i + 1][m.trainIdx].pt for m in good])
        H, mask = cv2.findHomography(pts2, pts1, cv2.RANSAC, 4.0)
        inliers = int(mask.sum()) if mask is not None else 0
        # Where does center of img i+1 map in img i?
        c2 = np.array([[[w / 2.0, h / 2.0]]], dtype=np.float32)
        c2_in_1 = cv2.perspectiveTransform(c2, H)[0, 0]
        dx = c2_in_1[0] - w / 2.0
        dy = c2_in_1[1] - h / 2.0
        # Approximate scale from Jacobian at center
        sx = np.hypot(H[0, 0], H[1, 0])
        sy = np.hypot(H[0, 1], H[1, 1])
        print(
            f"  {i:2d}->{i+1:2d} ({os.path.basename(paths[i]):14s} -> {os.path.basename(paths[i+1]):14s}): "
            f"good={len(good):4d}, inliers={inliers:4d}, dx={dx:+7.1f}px ({dx/w*100:+5.1f}%W), dy={dy:+6.1f}px, scale=({sx:.3f},{sy:.3f})"
        )


if __name__ == "__main__":
    analyze_side("north", "/Users/robgale/Downloads/Victoria Place (North Side)")
    analyze_side("south", "/Users/robgale/Downloads/Victoria Place (South Side)")
