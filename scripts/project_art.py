from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
ART = {
    "cyber-creepers": ("#f1ce91", "Cyber Creepers", """
      <rect x="22" y="23" width="170" height="83" rx="10"/>
      <path d="M22 42h170M95 57h77m-77 17h55m-55 16h36"/>
      <circle cx="56" cy="73" r="17"/><path d="M56 56v17h17"/>
    """),
    "patchwright": ("#a88cf0", "Patchwright", """
      <path d="M23 28h40l20 31h31l28-31h49M23 95h46l16-14h66l18 14h22"/>
      <circle cx="83" cy="59" r="7"/><circle cx="142" cy="28" r="7"/>
      <path d="m101 69 7 7 15-17" stroke-width="3"/>
    """),
    "ultra-core": ("#86d9ba", "Ultra Core", """
      <path d="M24 26v76h167M37 85 63 67 90 74 113 40 146 49 181 24"/>
      <path d="M37 91 63 80 90 89 113 65 146 74 181 50" stroke-dasharray="4 4"/>
      <circle cx="113" cy="40" r="5"/><circle cx="181" cy="24" r="5"/>
    """),
    "netra": ("#f1acb8", "NETRA", """
      <path d="M22 64h63m42 0h64M106 29v16m0 39v16"/>
      <rect x="85" y="45" width="42" height="39" rx="8"/><rect x="22" y="53" width="23" height="22" rx="5"/>
      <rect x="168" y="53" width="23" height="22" rx="5"/>
      <path d="M106 54v21m-10-10h20" stroke-width="3"/>
    """),
}
for slug, (color, title, art) in ART.items():
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="260" height="160" viewBox="0 0 260 160" role="img" aria-label="{title}">
  <rect width="260" height="160" rx="12" fill="#141c2d"/>
  <g transform="translate(24 9)" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    {art.strip()}
  </g>
  <text x="130" y="137" text-anchor="middle" fill="#f6f0ff" font-family="system-ui,sans-serif" font-size="17" font-weight="700">{title}</text>
</svg>
'''
    (ASSETS / f"{slug}.svg").write_text(svg, encoding="utf-8")
