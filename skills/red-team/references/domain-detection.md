# Domain Detection

## Contents
- Purpose
- Detection rules
- Multi-asset targets
- Override behavior
- Video is out of scope

## Purpose

Determine which adversary roster to load based on the asset's domain: landing page, ad creative (image), or ad copy. Auto-detection from path, MIME type, and content sniff. Override with `--domain <page|creative|copy>`.

## Detection Rules

| Input pattern | Domain | Roster |
|---------------|--------|--------|
| `*.html`, `*.htm` file | page | `adversary-roster-pages.md` |
| `http://`, `https://` URL | page | `adversary-roster-pages.md` |
| Directory containing `index.html` | page | `adversary-roster-pages.md` |
| `*.png`, `*.jpg`, `*.jpeg`, `*.webp`, `*.gif` file | creative | `adversary-roster-creative.md` |
| Image pasted/attached to the invoking message (no path given) | creative | `adversary-roster-creative.md` |
| `*.md`, `*.markdown`, `*.txt` file | copy (or prompt if sniff hits, see below) | `adversary-roster-copy.md` or `adversary-roster-prompt.md` |
| `*.docx` file | copy | `adversary-roster-copy.md` (convert via anthropic-skills:docx first if needed) |
| Raw text passed inline / pasted into the invoking message (no path) | copy (or prompt if sniff hits) | `adversary-roster-copy.md` or `adversary-roster-prompt.md` |
| Text file or pasted text that looks like an image-generation prompt | prompt | `adversary-roster-prompt.md` (use `--domain prompt` to force) |
| `*.mp4`, `*.mov`, `*.webm` | UNSUPPORTED | See "Video is out of scope" below |
| File without extension | ASK | Sniff content; if HTML tags present: page; if image bytes: creative; if plain text: copy |
| Path contains both image and HTML targets | ASK | Multi-asset: see "Multi-asset targets" below |

## Inline / Pasted Input Resolution

When `/red-team` is invoked without a path argument:

1. **Image attached to the message:** treat the attached image as the asset. Route to creative roster. If multiple images attached, ask which one to red-team (or run sequentially, one report per image).
2. **No image, but text follows the command:** treat the pasted text as the asset. Route to copy roster.
3. **No image AND no text follows the command:** ASK the user what to red-team (path, URL, paste copy, or attach image).
4. **Both image AND text in the same message:** ASK which one to red-team. Do not silently combine them, different domains, different rosters.

For inline copy: the orchestrator extracts the pasted text block (everything after the command line, excluding obvious wrapper words like "here's the copy:" or "here's the draft:"), strips leading/trailing whitespace, and treats that as the asset.

For attached images: the orchestrator reads the image directly via vision (no path needed), describes the visible content for the adversary subagents, and dispatches the creative roster with the image as context.

`--domain` override still works in all of these cases. Pass `--domain copy` to force copy routing on an HTML file, or `--domain creative` if you've described an ad in text form rather than attaching it.

## Multi-Asset Targets

If the user points at a directory containing both HTML and image assets (e.g., a full landing page directory with hero images, ad concepts in `assets/ads/`, and copy drafts in `copy/`), DO NOT silently combine them into one report. The adversary rosters are domain-specific and combining domains dilutes the critique.

Behavior:
1. List the asset domains found.
2. Ask the user: "I found pages, creatives, and copy in this directory. Which domain do you want red-teamed? Options: `page`, `creative`, `copy`, or `all` (runs three separate red-team passes sequentially)."
3. If `all`, run three sequential `/red-team` passes, one per domain. Each gets its own report.

## Override Behavior

`--domain page` / `--domain creative` / `--domain copy` / `--domain prompt` skips detection. Use when:
- Detection is wrong (rare).
- The user wants to red-team copy that's embedded in an HTML asset (force `--domain copy` on an `.html` file: extracts text content and applies copy adversaries to the prose).
- The user wants to red-team an asset by file path that the auto-detector misclassifies.
- The user wants to red-team an image-generation prompt BEFORE the image is generated (use `--domain prompt`, applies the pre-generation prompt roster which critiques spec quality, regen-cost risk, brand fidelity, safe-zone compliance, persona match, hook prediction, and banned visual patterns).

## Prompt-Domain Auto-Detection (Sniff Heuristic)

When the input is plain text or a `.md` / `.txt` file without an explicit `--domain` flag, the orchestrator sniffs for prompt-shaped markers before routing to copy by default:

- `--ref-images`, `--aspect-ratio`, `--ar`, `--style`, `--no` (CLI-style flags)
- Aspect ratio declarations ("9:16", "4:5", "1:1", "1080x1920", "1080x1350")
- Generation-spec keywords clustered together: "photo-realistic", "studio lighting", "shallow depth of field", "cinematic", "Nano Banana", "Midjourney", "Imagen", "Flux"
- The literal phrase "Render ALL text EXACTLY as written"
- Composition keywords: "rule of thirds", "centered composition", "low angle", "overhead shot"

If 3 or more markers detected: ask the user: "This looks like an image-generation prompt. Route to `--domain prompt` (pre-generation critique) or `--domain copy` (DR copy critique)?"

If 0-2 markers: default to copy routing.

`--domain prompt` flag forces the routing regardless of detection.

## Video Is Out Of Scope

Red-team does NOT support video files in v1. Reasons:
- Claude cannot watch video (pacing, delivery, editing, cuts are out of scope).
- Adversarial review of motion timing, voiceover pacing, and editing rhythm requires actual video perception.

If the user passes a video file, return:
> "Video red-team is out of scope in v1. I can red-team the script/copy (pass the script `.md`) or the storyboard (pass the storyboard `.html`). For motion timing critique, a human review is required until video-capable adversary models are added."

Document this constraint in the report so the user knows what was and wasn't reviewed.

## Edge Cases

- **PDF files** (sales letters, advertorial PDFs): convert to text via `anthropic-skills:pdf` first, then run `--domain copy`. The skill should detect `.pdf` and offer to do this automatically.
- **Live URL with mixed content** (landing page + embedded video + downloadable PDF): red-team the page only. Flag the video and PDF as out-of-scope or queue them for separate `--domain copy` passes.
- **Asset is a screenshot of a page** (PNG of a full page): treat as `--domain creative` by default. If the user wants the page's actual code red-teamed, they should pass the HTML source instead. Flag this in the report.
- **Asset is a Figma/design tool URL**: NOT SUPPORTED. Export to HTML or PNG first.
