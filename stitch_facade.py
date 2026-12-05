import argparse
import glob
import os
import cv2
import numpy as np
from PIL import Image, ImageOps
from scipy.optimize import least_squares


def load_image_exif(path, target_h=None):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if target_h is not None and im.height != target_h:
        scale = target_h / im.height
        new_w = int(round(im.width * scale))
        im = im.resize((new_w, target_h), Image.Resampling.LANCZOS)
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)


def estimate_vertical_rectification(img):
    """
    Estimate a homography that makes near-vertical architectural lines truly vertical
    and near-horizontal lines level (removing camera pitch & roll).
    """
    h, w = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # Focus on facade band (10% to 78% height) to avoid sky and road markings
    y0, y1 = int(0.10 * h), int(0.78 * h)
    roi = gray[y0:y1, :]

    lsd = cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD)
    lines, _, _, _ = lsd.detect(roi)
    if lines is None:
        return np.eye(3, dtype=np.float64)

    vert_lines = []
    horiz_lines = []
    for seg in lines.reshape(-1, 4):
        x1, ya, x2, yb = seg
        ya += y0
        yb += y0
        dx = x2 - x1
        dy = yb - ya
        length = np.hypot(dx, dy)
        if length < 0.03 * h:
            continue
        angle = np.degrees(np.arctan2(dy, dx))
        # Near vertical: |angle| around 90 deg
        if 78 < abs(angle) < 102:
            if dy < 0:
                x1, ya, x2, yb = x2, yb, x1, ya
            vert_lines.append((x1, ya, x2, yb, length))
        # Near horizontal: |angle| < 12 deg
        elif abs(angle) < 12:
            if dx < 0:
                x1, ya, x2, yb = x2, yb, x1, ya
            horiz_lines.append((x1, ya, x2, yb, length))

    if len(vert_lines) < 4:
        return np.eye(3, dtype=np.float64)

    # Fit tilt/pitch model:
    # We parameterize a small rotation (roll) + vertical perspective pitch (k_y) + horizontal yaw (k_x=0)
    # Centered at (w/2, h/2):
    cx, cy = w / 2.0, h / 2.0
    f_est = max(w, h) * 1.1  # approximate focal length in pixels

    def build_rect_H(params):
        roll, pitch, yaw = params  # radians
        # Rotation matrix R = Rz(roll) @ Rx(pitch) @ Ry(yaw)
        cr, sr = np.cos(roll), np.sin(roll)
        cp, sp = np.cos(pitch), np.sin(pitch)
        cyaw, syaw = np.cos(yaw), np.sin(yaw)
        Rz = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
        Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
        Ry = np.array([[cyaw, 0, syaw], [0, 1, 0], [-syaw, 0, cyaw]])
        R = Rz @ Rx @ Ry
        K = np.array([[f_est, 0, cx], [0, f_est, cy], [0, 0, 1]], dtype=np.float64)
        H = K @ R @ np.linalg.inv(K)
        return H / H[2, 2]

    v_arr = np.array(vert_lines)
    h_arr = np.array(horiz_lines) if len(horiz_lines) >= 2 else None

    def residuals(params):
        H = build_rect_H(params)
        res = []
        # Vertical lines should have dx' == 0
        p1 = np.column_stack([v_arr[:, 0], v_arr[:, 1], np.ones(len(v_arr))]) @ H.T
        p2 = np.column_stack([v_arr[:, 2], v_arr[:, 3], np.ones(len(v_arr))]) @ H.T
        p1 /= p1[:, 2:3]
        p2 /= p2[:, 2:3]
        dx = p2[:, 0] - p1[:, 0]
        dy = p2[:, 1] - p1[:, 1]
        wt = np.sqrt(v_arr[:, 4] / h)
        res.append(wt * (dx / (np.abs(dy) + 1e-6)) * 100.0)

        # Horizontal lines should have dy' == 0 (if available)
        if h_arr is not None:
            q1 = np.column_stack([h_arr[:, 0], h_arr[:, 1], np.ones(len(h_arr))]) @ H.T
            q2 = np.column_stack([h_arr[:, 2], h_arr[:, 3], np.ones(len(h_arr))]) @ H.T
            q1 /= q1[:, 2:3]
            q2 /= q2[:, 2:3]
            hdx = q2[:, 0] - q1[:, 0]
            hdy = q2[:, 1] - q1[:, 1]
            hwt = np.sqrt(h_arr[:, 4] / w)
            res.append(hwt * (hdy / (np.abs(hdx) + 1e-6)) * 60.0)

        # Gentle regularization on yaw so it doesn't drift wildly
        res.append(np.array([params[2] * 30.0]))
        return np.concatenate(res)

    sol = least_squares(
        residuals,
        x0=[0.0, 0.0, 0.0],
        loss="soft_l1",
        f_scale=1.0,
        bounds=([-0.15, -0.25, -0.20], [0.15, 0.25, 0.20]),
    )
    return build_rect_H(sol.x)


def warp_rectified(img, H_rect):
    h, w = img.shape[:2]
    # Keep same canvas size centered at image center
    corners = np.float32([[0, 0], [w, 0], [w, h], [0, h]]).reshape(-1, 1, 2)
    warped_c = cv2.perspectiveTransform(corners, H_rect).reshape(-1, 2)
    # Shift slightly only if needed? Better to keep center fixed so all frames share same center
    # Adjust translation so center maps to (w/2, h/2)
    center = np.array([[[w / 2.0, h / 2.0]]], dtype=np.float32)
    wc = cv2.perspectiveTransform(center, H_rect)[0, 0]
    T = np.array([[1, 0, w / 2.0 - wc[0]], [0, 1, h / 2.0 - wc[1]], [0, 0, 1]], dtype=np.float64)
    M = T @ H_rect
    warped = cv2.warpPerspective(img, M, (w, h), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT)
    mask = cv2.warpPerspective(np.full((h, w), 255, dtype=np.uint8), M, (w, h), flags=cv2.INTER_NEAREST)
    return warped, mask, M


def match_facade_pair(img1, img2, mask1, mask2):
    """
    Match SIFT features in the upper facade region (y in [0.08*h, 0.72*h]) to avoid
    cars/road parallax, and fit a constrained similarity + slight perspective or affine model.
    Returns (pts1, pts2) inliers.
    """
    h, w = img1.shape[:2]
    sift = cv2.SIFT_create(nfeatures=5000)

    def facade_mask(m):
        fm = m.copy()
        fm[: int(0.06 * h), :] = 0
        fm[int(0.78 * h) :, :] = 0
        return fm

    g1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    g2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
    kp1, des1 = sift.detectAndCompute(g1, facade_mask(mask1))
    kp2, des2 = sift.detectAndCompute(g2, facade_mask(mask2))

    bf = cv2.BFMatcher(cv2.NORM_L2)
    matches = bf.knnMatch(des1, des2, k=2)
    good = [m for m, n in matches if m.distance < 0.72 * n.distance]
    if len(good) < 15:
        good = [m for m, n in matches if m.distance < 0.78 * n.distance]
    if len(good) < 12:
        return None, None

    pts1 = np.float32([kp1[m.queryIdx].pt for m in good])
    pts2 = np.float32([kp2[m.trainIdx].pt for m in good])

    # Pre-filter to dominant (dx, dy) mode to prevent RANSAC locking onto a repetitive window bay
    dxs = pts1[:, 0] - pts2[:, 0]
    dys = pts1[:, 1] - pts2[:, 1]
    bin_w = max(40.0, 0.04 * w)
    bins = np.arange(dxs.min() - bin_w, dxs.max() + 2 * bin_w, bin_w)
    counts, edges = np.histogram(dxs, bins=bins)
    peak_idx = int(np.argmax(counts))
    peak_dx = 0.5 * (edges[peak_idx] + edges[peak_idx + 1])
    mode_mask = (np.abs(dxs - peak_dx) < 2.2 * bin_w) & (np.abs(dys - np.median(dys[np.abs(dxs - peak_dx) < 2.2 * bin_w])) < 0.08 * h)
    if mode_mask.sum() >= 12:
        pts1 = pts1[mode_mask]
        pts2 = pts2[mode_mask]

    # Use RANSAC with similarity transform (4 DOF) to prevent degenerate scale/perspective matches
    thresh = max(4.0, 0.004 * h)
    M, inl = cv2.estimateAffinePartial2D(
        pts2, pts1, method=cv2.RANSAC, ransacReprojThreshold=thresh, maxIters=5000, confidence=0.995
    )
    if M is None or inl is None:
        return None, None
    s = np.hypot(M[0, 0], M[1, 0])
    ang = np.degrees(np.arctan2(M[1, 0], M[0, 0]))
    dx = np.median(pts1[inl.ravel().astype(bool), 0] - pts2[inl.ravel().astype(bool), 0])
    if not (0.85 <= s <= 1.18) or abs(ang) > 6.0 or dx <= 0.01 * w:
        return None, None
    inl = inl.ravel().astype(bool)
    return pts1[inl], pts2[inl]


def global_align_frames(imgs, masks):
    """
    Since frames are already vertically rectified, align them globally with per-frame:
    (tx_i, ty_i, log_s_i, theta_i)
    with strict bounds so scale stays near 1.0 and rotation near 0.
    """
    n = len(imgs)
    h, w = imgs[0].shape[:2]
    cx, cy = w / 2.0, h / 2.0

    # Collect pairwise inlier matches (i -> i+1, and i -> i+2 if consistent with sequential)
    pair_matches = []
    seq_dx = {}
    for i in range(n - 1):
        p1, p2 = match_facade_pair(imgs[i], imgs[i + 1], masks[i], masks[i + 1])
        if p1 is not None and len(p1) >= 18:
            pair_matches.append((i, i + 1, p1, p2))
            seq_dx[i] = float(np.median(p1[:, 0] - p2[:, 0]))
            print(f"  Matched {i:2d} <-> {i+1:2d}: {len(p1)} facade inliers (dx={seq_dx[i]:+.1f})")

    for i in range(n - 2):
        if i not in seq_dx or (i + 1) not in seq_dx:
            continue
        p1, p2 = match_facade_pair(imgs[i], imgs[i + 2], masks[i], masks[i + 2])
        if p1 is not None and len(p1) >= 25:
            dx_02 = float(np.median(p1[:, 0] - p2[:, 0]))
            expected = seq_dx[i] + seq_dx[i + 1]
            if abs(dx_02 - expected) < 0.12 * w:
                pair_matches.append((i, i + 2, p1, p2))
                print(f"  Matched {i:2d} <-> {i+2:2d}: {len(p1)} facade inliers (dx={dx_02:+.1f})")
            else:
                print(f"  Rejected {i:2d} <-> {i+2:2d}: dx={dx_02:+.1f} vs expected {expected:+.1f} (repetitive bay)")

    # Initialize parameters from sequential median translations
    # Per frame i: [tx, ty, log_s, theta]. Fix frame 0 tx=0, ty=0.
    init_p = np.zeros((n, 4), dtype=np.float64)
    for idx in range(1, n):
        found = [m for m in pair_matches if m[0] == idx - 1 and m[1] == idx]
        if found:
            _, _, p1, p2 = found[0]
            d = np.median(p1 - p2, axis=0)
            init_p[idx, 0] = init_p[idx - 1, 0] + d[0]
            init_p[idx, 1] = init_p[idx - 1, 1] + d[1]

    # Pack: [log_s_0, theta_0, tx_1, ty_1, log_s_1, theta_1, ...]
    def pack(P):
        return np.concatenate([P[0, 2:4], P[1:].ravel()])

    def unpack(x):
        P = np.zeros((n, 4), dtype=np.float64)
        P[0, 2:4] = x[:2]
        P[1:] = x[2:].reshape(n - 1, 4)
        return P

    x0 = pack(init_p)
    lb = np.full_like(x0, -np.inf)
    ub = np.full_like(x0, np.inf)
    # Bound log_s and theta for frame 0 and all subsequent frames
    lb[0], ub[0] = -0.035, 0.035
    lb[1], ub[1] = -0.008, 0.008
    for i in range(n - 1):
        base = 2 + i * 4
        lb[base + 2], ub[base + 2] = -0.035, 0.035
        lb[base + 3], ub[base + 3] = -0.008, 0.008

    def transform_pts(pts, p):
        tx, ty, ls, th = p
        s = np.exp(ls)
        c, sn = np.cos(th), np.sin(th)
        dx = pts[:, 0] - cx
        dy = pts[:, 1] - cy
        X = s * (c * dx - sn * dy) + cx + tx
        Y = s * (sn * dx + c * dy) + cy + ty
        return np.column_stack([X, Y])

    def residuals(x):
        P = unpack(x)
        res = []
        for i, j, p1, p2 in pair_matches:
            q1 = transform_pts(p1, P[i])
            q2 = transform_pts(p2, P[j])
            res.append((q1 - q2).ravel())
        # Keep mean log_s = 0 and mean theta = 0, plus smoothness and strong rotation damping
        res.append(np.array([P[:, 2].sum() * 500.0, P[:, 3].sum() * 1000.0]))
        res.append(np.diff(P[:, 2]) * 400.0)
        res.append(P[:, 2] * 150.0)
        res.append(P[:, 3] * 1500.0)
        # Penalize cumulative vertical bow/dip by gently pulling ty toward 0
        res.append(P[:, 1] * 1.5)
        return np.concatenate(res)

    sol = least_squares(residuals, x0, bounds=(lb, ub), loss="soft_l1", f_scale=2.5, max_nfev=250)
    P = unpack(sol.x)

    # Remove overall linear vertical slope if tiny (level the whole street slightly if desired?
    # Better: only remove residual global tilt if it's < 0.5 deg, or keep true relative ty)
    # Build 2x3 affine matrices for each frame
    Ms = []
    for i in range(n):
        tx, ty, ls, th = P[i]
        s = np.exp(ls)
        c, sn = np.cos(th), np.sin(th)
        A = np.array([
            [s * c, -s * sn, cx + tx - s * (c * cx - sn * cy)],
            [s * sn, s * c, cy + ty - s * (sn * cx + c * cy)],
        ], dtype=np.float64)
        Ms.append(A)
        print(f"  Frame {i:2d}: tx={tx:7.1f}, ty={ty:+6.1f}, scale={s:.4f}, rot={np.degrees(th):+5.2f} deg")
    return Ms


def compensate_exposure_gain(warped_imgs, warped_masks):
    """
    Compute per-image multiplicative gain (per BGR channel) using overlapping facade regions,
    regularized around 1.0 so average brightness is preserved.
    """
    n = len(warped_imgs)
    h, w = warped_imgs[0].shape[:2]
    y0, y1 = int(0.12 * h), int(0.72 * h)

    # Collect median BGR ratios for overlapping consecutive pairs
    ratios = []
    for i in range(n - 1):
        ov = (warped_masks[i][y0:y1] > 0) & (warped_masks[i + 1][y0:y1] > 0)
        if ov.sum() < 5000:
            continue
        p1 = warped_imgs[i][y0:y1][ov].astype(np.float32)
        p2 = warped_imgs[i + 1][y0:y1][ov].astype(np.float32)
        # Ignore very dark or saturated pixels
        valid = (p1.min(axis=1) > 25) & (p1.max(axis=1) < 240) & (p2.min(axis=1) > 25) & (p2.max(axis=1) < 240)
        if valid.sum() < 2000:
            continue
        m1 = np.median(p1[valid], axis=0)
        m2 = np.median(p2[valid], axis=0)
        ratios.append((i, i + 1, np.log(m1 / (m2 + 1e-6))))

    # Solve for log_gain[i] per channel: log_gain[j] - log_gain[i] = log(m1/m2), sum(log_gain)=0
    gains = np.ones((n, 3), dtype=np.float32)
    if ratios:
        for ch in range(3):
            A = []
            b = []
            for i, j, lr in ratios:
                row = np.zeros(n)
                row[j] = 1.0
                row[i] = -1.0
                A.append(row)
                b.append(lr[ch])
            # Zero-mean constraint
            A.append(np.ones(n) * 0.5)
            b.append(0.0)
            A = np.array(A)
            b = np.array(b)
            lg, _, _, _ = np.linalg.lstsq(A, b, rcond=None)
            lg = np.clip(lg, -0.35, 0.35)
            gains[:, ch] = np.exp(lg)

    out = []
    for i, img in enumerate(warped_imgs):
        adj = np.clip(img.astype(np.float32) * gains[i], 0, 255).astype(np.uint8)
        out.append(adj)
    return out


def dp_vertical_seam(imgA, imgB, maskA, maskB, x_start, x_end):
    """
    Find optimal vertical seam x(y) in [x_start, x_end) between imgA (left) and imgB (right)
    using dynamic programming to avoid cutting through cars, lampposts, or parallax objects.
    """
    h = imgA.shape[0]
    w_ov = x_end - x_start
    if w_ov <= 4:
        return np.full(h, (x_start + x_end) // 2, dtype=np.int32)

    a = imgA[:, x_start:x_end].astype(np.float32)
    b = imgB[:, x_start:x_end].astype(np.float32)
    ma = maskA[:, x_start:x_end] > 0
    mb = maskB[:, x_start:x_end] > 0
    both = ma & mb

    diff = np.linalg.norm(a - b, axis=2)
    # Also penalize gradient differences
    ga = cv2.Sobel(cv2.cvtColor(imgA[:, x_start:x_end], cv2.COLOR_BGR2GRAY), cv2.CV_32F, 1, 0)
    gb = cv2.Sobel(cv2.cvtColor(imgB[:, x_start:x_end], cv2.COLOR_BGR2GRAY), cv2.CV_32F, 1, 0)
    gdiff = np.abs(ga - gb)

    cost = (diff ** 1.4) + gdiff
    # Weight bottom 34% (cars/street parallax zone) 4x higher so seams route around cars
    car_zone = np.ones(h, dtype=np.float32)
    car_zone[int(0.66 * h) :] = 4.0
    cost *= car_zone[:, None]

    # Very gentle preference for center of overlap so seam stays near middle on uniform regions
    xs = np.arange(w_ov, dtype=np.float32)
    center_pen = 0.002 * np.abs(xs - w_ov / 2.0)
    cost += center_pen[None, :]

    # Strongly penalize pixels where one image is invalid (outside border)
    cost[~both] += 5000.0

    # DP forward pass
    dp = np.zeros_like(cost)
    back = np.zeros((h, w_ov), dtype=np.int16)
    dp[0] = cost[0]

    for y in range(1, h):
        prev = dp[y - 1]
        # High step penalty keeps seam nearly vertical so it cannot snake across cars
        c0 = prev
        c_left = np.empty_like(prev)
        c_left[0] = 1e12
        c_left[1:] = prev[:-1] + 60.0
        c_right = np.empty_like(prev)
        c_right[-1] = 1e12
        c_right[:-1] = prev[1:] + 60.0

        stacked = np.stack([c_left, c0, c_right], axis=0)
        best_idx = np.argmin(stacked, axis=0)
        dp[y] = cost[y] + np.take_along_axis(stacked, best_idx[None, :], axis=0)[0]
        back[y] = best_idx - 1  # -1 means came from x-1, 0 from x, +1 from x+1

    seam = np.zeros(h, dtype=np.int32)
    cur = int(np.argmin(dp[-1]))
    seam[-1] = cur
    for y in range(h - 1, 0, -1):
        cur = int(np.clip(cur + back[y, cur], 0, w_ov - 1))
        seam[y - 1] = cur

    return seam + x_start


def multiband_blend_pair(canvas, canvas_mask, next_img, next_mask, seam_x, blend_half_w=18, levels=5):
    """
    Blend next_img onto canvas along vertical seam_x(y) using a Laplacian pyramid.
    Left of seam_x uses canvas, right of seam_x uses next_img.
    """
    h, w = canvas.shape[:2]
    # Build soft transition mask: 0 = canvas (left), 1 = next_img (right)
    xs = np.arange(w, dtype=np.float32)[None, :]
    sx = seam_x[:, None].astype(np.float32)
    alpha = np.clip((xs - (sx - blend_half_w)) / (2.0 * blend_half_w), 0.0, 1.0)

    # Respect valid masks: where canvas_mask == 0 and next_mask > 0 -> alpha = 1
    # where next_mask == 0 -> alpha = 0
    cm = canvas_mask > 0
    nm = next_mask > 0
    alpha[~nm] = 0.0
    alpha[nm & ~cm] = 1.0

    # Restrict blending to bounding box of overlap + margin for speed
    valid_cols = np.where(nm.any(axis=0))[0]
    if len(valid_cols) == 0:
        return canvas, canvas_mask
    x0 = max(0, int(valid_cols[0]) - 128)
    x1 = min(w, int(valid_cols[-1]) + 128)
    # Make width multiple of 2^levels for pyramid
    mult = 1 << levels
    pad_r = (mult - ((x1 - x0) % mult)) % mult
    if x1 + pad_r <= w:
        x1 += pad_r
    else:
        x0 = max(0, x0 - pad_r)
        pad_r2 = (mult - ((x1 - x0) % mult)) % mult
        x1 = min(w, x1 + pad_r2)

    sub_a = canvas[:, x0:x1].astype(np.float32)
    sub_b = next_img[:, x0:x1].astype(np.float32)
    sub_cm = cm[:, x0:x1]
    sub_nm = nm[:, x0:x1]
    # Fill invalid pixels from the other image to prevent black-border bleeding in pyramid
    sub_a[~sub_cm & sub_nm] = sub_b[~sub_cm & sub_nm]
    sub_b[~sub_nm & sub_cm] = sub_a[~sub_nm & sub_cm]
    sub_m = alpha[:, x0:x1]

    # Ensure height is padded to multiple of 2^levels
    pad_h = (mult - (h % mult)) % mult
    if pad_h > 0:
        sub_a = cv2.copyMakeBorder(sub_a, 0, pad_h, 0, 0, cv2.BORDER_REFLECT)
        sub_b = cv2.copyMakeBorder(sub_b, 0, pad_h, 0, 0, cv2.BORDER_REFLECT)
        sub_m = cv2.copyMakeBorder(sub_m, 0, pad_h, 0, 0, cv2.BORDER_REFLECT)

    # Gaussian pyramids
    gpA, gpB, gpM = [sub_a], [sub_b], [sub_m]
    for _ in range(levels):
        gpA.append(cv2.pyrDown(gpA[-1]))
        gpB.append(cv2.pyrDown(gpB[-1]))
        gpM.append(cv2.pyrDown(gpM[-1]))

    # Laplacian pyramids
    lpA = [gpA[-1]]
    lpB = [gpB[-1]]
    for lvl in range(levels - 1, -1, -1):
        upA = cv2.pyrUp(gpA[lvl + 1], dstsize=(gpA[lvl].shape[1], gpA[lvl].shape[0]))
        upB = cv2.pyrUp(gpB[lvl + 1], dstsize=(gpB[lvl].shape[1], gpB[lvl].shape[0]))
        lpA.append(gpA[lvl] - upA)
        lpB.append(gpB[lvl] - upB)

    # Blend at each level
    LS = []
    for la, lb, gm in zip(lpA, lpB, reversed(gpM)):
        gm3 = gm[:, :, None]
        LS.append(la * (1.0 - gm3) + lb * gm3)

    blended = LS[0]
    for lvl in range(1, len(LS)):
        blended = cv2.pyrUp(blended, dstsize=(LS[lvl].shape[1], LS[lvl].shape[0])) + LS[lvl]

    blended = np.clip(blended[:h, :], 0, 255).astype(np.uint8)
    canvas[:, x0:x1] = blended
    canvas_mask[:, x0:x1] = np.maximum(canvas_mask[:, x0:x1], next_mask[:, x0:x1])
    return canvas, canvas_mask


def stitch_folder(folder, out_path, target_h=2400, debug_prefix=None):
    paths = sorted(glob.glob(os.path.join(folder, "*.jpeg")))
    print(f"\n=== Stitching {len(paths)} images from {folder} (target_h={target_h}) ===")

    # 1. Load and vertically rectify each image
    rect_imgs, rect_masks = [], []
    for idx, p in enumerate(paths):
        img = load_image_exif(p, target_h=target_h)
        H_rect = estimate_vertical_rectification(img)
        wimg, wmask, _ = warp_rectified(img, H_rect)
        rect_imgs.append(wimg)
        rect_masks.append(wmask)
    print("  1. Vertical perspective rectification complete.")

    # 2. Global alignment
    Ms = global_align_frames(rect_imgs, rect_masks)
    print("  2. Global alignment complete.")

    # 3. Compute canvas bounds
    h, w = rect_imgs[0].shape[:2]
    corners = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    all_pts = []
    for M in Ms:
        pts = (np.column_stack([corners, np.ones(4)]) @ M.T)
        all_pts.append(pts)
    all_pts = np.vstack(all_pts)
    min_x, min_y = np.floor(all_pts.min(axis=0)).astype(int)
    max_x, max_y = np.ceil(all_pts.max(axis=0)).astype(int)
    canvas_w = int(max_x - min_x)
    canvas_h = int(max_y - min_y)
    print(f"  3. Canvas size: {canvas_w} x {canvas_h}")

    # Warp each frame onto canvas
    warped_imgs = []
    warped_masks = []
    centers_x = []
    for i, (img, msk, M) in enumerate(zip(rect_imgs, rect_masks, Ms)):
        M_shift = M.copy()
        M_shift[0, 2] -= min_x
        M_shift[1, 2] -= min_y
        wi = cv2.warpAffine(img, M_shift, (canvas_w, canvas_h), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT)
        wm = cv2.warpAffine(msk, M_shift, (canvas_w, canvas_h), flags=cv2.INTER_NEAREST)
        warped_imgs.append(wi)
        warped_masks.append(wm)
        cx_world = (M_shift[0, 0] * (w / 2.0) + M_shift[0, 1] * (h / 2.0) + M_shift[0, 2])
        centers_x.append(cx_world)

    # 4. Exposure & color compensation
    warped_imgs = compensate_exposure_gain(warped_imgs, warped_masks)
    print("  4. Exposure & white-balance compensation complete.")

    # 5. Progressive DP seam + multi-band blend
    canvas = warped_imgs[0].copy()
    canvas_mask = warped_masks[0].copy()
    seam_vis = None
    if debug_prefix:
        seam_vis = np.zeros((canvas_h, canvas_w, 3), dtype=np.uint8)

    for i in range(1, len(warped_imgs)):
        # Allow seam search across a generous window inside the valid overlap
        # so DP can route completely around parked cars and lampposts
        c_prev = int(centers_x[i - 1])
        c_curr = int(centers_x[i])
        pad = int(round(0.22 * target_h))
        # Find valid horizontal overlap of canvas_mask and warped_masks[i]
        ov_cols = np.where((canvas_mask > 0).any(axis=0) & (warped_masks[i] > 0).any(axis=0))[0]
        ov_lo = int(ov_cols[0]) + 80 if len(ov_cols) > 200 else 0
        ov_hi = int(ov_cols[-1]) - 80 if len(ov_cols) > 200 else canvas_w
        x_lo = max(ov_lo, min(c_prev, c_curr) - pad)
        x_hi = min(ov_hi, max(c_prev, c_curr) + pad)
        if x_hi - x_lo < 60:
            mid = (c_prev + c_curr) // 2
            x_lo = max(ov_lo, mid - 100)
            x_hi = min(ov_hi, mid + 100)

        seam_x = dp_vertical_seam(canvas, warped_imgs[i], canvas_mask, warped_masks[i], x_lo, x_hi)
        canvas, canvas_mask = multiband_blend_pair(canvas, canvas_mask, warped_imgs[i], warped_masks[i], seam_x)
        if seam_vis is not None:
            for y in range(canvas_h):
                cv2.circle(seam_vis, (int(seam_x[y]), y), 2, (0, 255, 0), -1)
        print(f"  5. Blended frame {i:2d}/{len(warped_imgs)-1} (seam x in [{seam_x.min()}, {seam_x.max()}])")

    # 6. Auto-crop black top/bottom/left/right margins cleanly
    col_cov = (canvas_mask > 0).mean(axis=0)
    xs_valid = np.where(col_cov > 0.65)[0]
    x_crop0, x_crop1 = int(xs_valid[0]), int(xs_valid[-1]) + 1
    row_cov = (canvas_mask[:, x_crop0:x_crop1] > 0).mean(axis=1)
    ys_valid = np.where(row_cov >= 0.995)[0]
    if len(ys_valid) == 0:
        ys_valid = np.where(row_cov >= 0.95)[0]
    y_crop0, y_crop1 = int(ys_valid[0]) + 4, int(ys_valid[-1]) - 3

    final_img = canvas[y_crop0:y_crop1, x_crop0:x_crop1]
    print(f"  6. Cropped final size: {final_img.shape[1]} x {final_img.shape[0]}")

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    cv2.imwrite(out_path, final_img, [cv2.IMWRITE_JPEG_QUALITY, 94])
    print(f"  Saved: {out_path}")

    if debug_prefix:
        # Save a 3000px-wide preview with seam lines overlaid
        overlay = cv2.addWeighted(canvas, 1.0, seam_vis, 0.8, 0)[y_crop0:y_crop1, x_crop0:x_crop1]
        scale = min(1.0, 3200.0 / overlay.shape[1])
        prev = cv2.resize(overlay, (int(overlay.shape[1] * scale), int(overlay.shape[0] * scale)), interpolation=cv2.INTER_AREA)
        cv2.imwrite(f"{debug_prefix}_seams_preview.jpg", prev, [cv2.IMWRITE_JPEG_QUALITY, 88])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--height", type=int, default=2400)
    args = parser.parse_args()

    work_dir = "/Users/robgale/.gemini/antigravity/scratch/victoria-place-stitch"
    stitch_folder(
        "/Users/robgale/Downloads/Victoria Place (North Side)",
        os.path.join(work_dir, "output", "victoria_place_north.jpg"),
        target_h=args.height,
        debug_prefix=os.path.join(work_dir, "debug", "north"),
    )
    stitch_folder(
        "/Users/robgale/Downloads/Victoria Place (South Side)",
        os.path.join(work_dir, "output", "victoria_place_south.jpg"),
        target_h=args.height,
        debug_prefix=os.path.join(work_dir, "debug", "south"),
    )
