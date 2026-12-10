# Visual Bible

## Art Direction
Clean, modern 2D flat-plus-glow motion graphics set against a deep midnight-navy digital canvas. Smooth, organic easing (`ease_out_cubic`, `ease_out_back`, `ease_in_out_sine`), subtle ambient grid/particles, and clear silhouette contrast.

## Color Palette
- **Background Deep**: `#0B1020` (Midnight Navy)
- **Background Mid**: `#131B33` (Slate Indigo)
- **Grid / Subtle Lines**: `#1E2A4A`
- **Primary Accent (Good Signal / Nia)**: `#22D3EE` (Electric Cyan)
- **Secondary Accent (Insight / Mastery)**: `#FBBF24` (Warm Amber Gold)
- **Error / Loss Signal**: `#FB7185` (Coral Rose)
- **Network Violet**: `#A78BFA` (Soft Violet)
- **Text Primary**: `#F8FAFC` (Crisp Off-White)
- **Text Muted**: `#94A3B8` (Cool Slate)

## Character Sheet: "Nia" (Neural Bot)
- **Role**: Curious, expressive AI agent guide.
- **Proportions**: Rounded pill/orb torso (`R ≈ 90px` at 1080p), floating expressive hands, spring-mounted glowing antenna on top, dark visor face (`#0F172A`) with glowing cyan/amber eyes that blink, squint, widen, or turn into happy arcs (`^ ^`).
- **Motion Rules**:
  - Continuous gentle hover bobbing (`sin(t)`).
  - Squash-and-stretch on jumps, throws, and surprises.
  - Antenna tips lag behind head motion (follow-through) and change color with emotion (Cyan = curious, Coral = error/confused, Gold = eureka/mastery).

## Safe Areas (9:16 — 1080×1920)
- **Top Safe Margin**: `y >= 180px` (avoids status bar / platform headers)
- **Bottom Safe Margin**: `y <= 1560px` (avoids TikTok/Reels/Shorts captions & buttons)
- **Right Safe Margin**: `x <= 920px` for interactive UI zones (avoid placing critical labels on far right lower half)
- **Title Zone**: `y = 220–360px`
- **Primary Stage**: `y = 420–1280px`
- **Caption Zone**: `y = 1340–1500px`
