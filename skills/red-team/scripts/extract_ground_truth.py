#!/usr/bin/env python3
"""Ground-truth extraction for red-team creative/prompt domains (Phase 0.5).

Extracts the VERIFIED facts of an image so adversaries reason from fact, not perception:
  - overlay_text  : exact rendered copy (OCR-authoritative)
  - people / product / layout / colors / format_guess (vision-authoritative)

Best-effort + portable. Degrades gracefully:
  OCR    : tesseract if installed, else macOS `shortcuts`/Vision if available, else vision-model text.
  Vision : Gemini (GEMINI_API_KEY) if available, else skipped with a note.

Usage:  python3 extract_ground_truth.py <image_path>   ->  prints JSON ground_truth to stdout
Exit 0 always (returns a partial object + "notes" rather than failing the red-team run).
"""
import os, sys, json, base64, shutil, subprocess, urllib.request

def ocr_text(path):
    # 1) tesseract (cross-platform)
    if shutil.which("tesseract"):
        try:
            out = subprocess.run(["tesseract", path, "-", "--psm", "11"],
                                 capture_output=True, text=True, timeout=60)
            t = "\n".join(l.strip() for l in out.stdout.splitlines() if l.strip())
            if t: return t, "tesseract"
        except Exception:
            pass
    # 2) macOS Vision via `shortcuts` (if the user has an "Extract Text" shortcut) -- best effort
    if sys.platform == "darwin" and shutil.which("shortcuts"):
        try:
            out = subprocess.run(["shortcuts", "run", "Extract Text from Image", "-i", path],
                                 capture_output=True, text=True, timeout=60)
            if out.stdout.strip(): return out.stdout.strip(), "macos-shortcuts"
        except Exception:
            pass
    return None, None

def gemini_describe(path, ocr_hint):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return None, "no GEMINI_API_KEY"
    try:
        img_b64 = base64.b64encode(open(path, "rb").read()).decode()
        prompt = (
            "Return ONLY JSON with keys: people (list of {approx_age_band, apparent_gender, dress, "
            "setting}), people_count (int), product_present (bool), product_description (str), "
            "layout_regions (object top_left/top_right/center/bottom), dominant_colors (list), "
            "format_guess (str). Count people EXACTLY; if zero, people_count=0 and people=[]. "
            "Do NOT read or paraphrase overlay text (OCR handles that). "
            f"For context only, OCR found this text: {ocr_hint or '(none)'}."
        )
        body = {"contents": [{"parts": [
            {"text": prompt},
            {"inline_data": {"mime_type": "image/png", "data": img_b64}}
        ]}], "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
        url = ("https://generativelanguage.googleapis.com/v1beta/models/"
               "gemini-2.0-flash:generateContent?key=" + key)
        req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        resp = json.loads(urllib.request.urlopen(req, timeout=90).read())
        txt = resp["candidates"][0]["content"]["parts"][0]["text"]
        return json.loads(txt), None
    except Exception as e:
        return None, f"gemini error: {e}"

def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "usage: extract_ground_truth.py <image>"})); return
    path = sys.argv[1]
    gt = {"image": os.path.basename(path), "overlay_text": [], "people": [], "people_count": None,
          "product_present": None, "product_description": None, "layout_regions": {},
          "dominant_colors": [], "format_guess": None, "notes": []}
    if not os.path.exists(path):
        gt["notes"].append("file not found"); print(json.dumps(gt)); return

    text, ocr_src = ocr_text(path)
    if text:
        gt["overlay_text"] = [l for l in text.splitlines() if l.strip()]
        gt["notes"].append(f"overlay_text via {ocr_src} (authoritative for copy)")
    else:
        gt["notes"].append("OCR unavailable; overlay_text low-confidence (vision/perception only)")

    scene, err = gemini_describe(path, text)
    if scene:
        for k in ("people", "people_count", "product_present", "product_description",
                  "layout_regions", "dominant_colors", "format_guess"):
            if k in scene: gt[k] = scene[k]
        gt["notes"].append("scene via gemini vision")
    else:
        gt["notes"].append(f"vision scene unavailable ({err}); people/age claims are model-perceived "
                           "-> downgrade image-perception findings to medium confidence")
    print(json.dumps(gt, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
