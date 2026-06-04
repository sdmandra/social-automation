import os
from jinja2 import Template
from datetime import datetime
import base64

try:
    from weasyprint import HTML
    WEASYPRINT_OK = True
except Exception:
    WEASYPRINT_OK = False

def image_to_base64(image_path):
    try:
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    except Exception:
        return None

TEMPLATE = """<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
body { font-family: Arial, sans-serif; padding: 40px; color: #333; }
h1 { color: #1a1a2e; border-bottom: 3px solid #4F8EF7; padding-bottom: 10px; }
.meta { color: #888; font-size: 13px; margin-bottom: 30px; }
.post { border: 1px solid #ddd; border-radius: 8px; padding: 20px; margin: 20px 0; }
.platform { background: #4F8EF7; color: white; padding: 4px 12px; border-radius: 20px; font-size: 12px; }
.scheduled { color: #555; margin: 10px 0; font-size: 13px; }
.caption { font-size: 15px; line-height: 1.6; margin: 12px 0; }
.images img { max-width: 300px; max-height: 300px; border-radius: 8px; margin: 5px; }
.no-image { color: #aaa; font-size: 13px; font-style: italic; }
</style>
</head>
<body>
<h1>Content Calendar Report</h1>
<p class="meta">Δημιουργήθηκε: {{ date }} | Συνολο posts: {{ posts|length }}</p>
{% for post in posts %}
<div class="post">
<span class="platform">{{ post.platform }}</span>
<p class="scheduled">{{ post.scheduled_time }}</p>
<p class="caption">{{ post.caption }}</p>
<div class="images">
{% if post.images %}
{% for img in post.images %}
<img src="data:image/jpeg;base64,{{ img }}"/>
{% endfor %}
{% else %}
<p class="no-image">Βιντεο - δεν εμφανιζεται preview</p>
{% endif %}
</div>
</div>
{% endfor %}
</body>
</html>"""

def generate_pdf(posts, filename="report.pdf"):
    for post in posts:
        b64_images = []
        for img_path in post.get("images", []):
            b64 = image_to_base64(img_path)
            if b64:
                b64_images.append(b64)
            try:
                os.remove(img_path)
            except Exception:
                pass
        post["images"] = b64_images

    html = Template(TEMPLATE).render(
        posts=posts,
        date=datetime.now().strftime("%d/%m/%Y %H:%M")
    )

    if WEASYPRINT_OK:
        HTML(string=html).write_pdf(filename)
        print(f"PDF δημιουργηθηκε: {filename}")
    else:
        html_file = filename.replace(".pdf", ".html")
        with open(html_file, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"HTML δημιουργηθηκε: {html_file}")

    return filename