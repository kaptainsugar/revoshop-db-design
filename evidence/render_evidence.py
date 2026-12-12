"""
Renders the curl / psql evidence as clean terminal-style PNG images,
so they can be dropped into the submission as supporting screenshots
alongside (or instead of) literal Postman/pgAdmin screenshots.

Not fancy — monospace text on a dark terminal background, one image
per endpoint/check. Run once; output goes in this same folder.
"""
from PIL import Image, ImageDraw, ImageFont
import os

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
]


def get_font(size=18, bold=False):
    path = None
    for c in FONT_CANDIDATES:
        if "Bold" in c and bold and os.path.exists(c):
            path = c
            break
        if "Bold" not in c and not bold and os.path.exists(c):
            path = c
    if path:
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def wrap_lines(lines, max_chars=118):
    wrapped = []
    for line in lines:
        if len(line) <= max_chars:
            wrapped.append(line)
        else:
            while len(line) > max_chars:
                wrapped.append(line[:max_chars])
                line = "    " + line[max_chars:]
            wrapped.append(line)
    return wrapped


def render(lines, out_path, title=None, width=1180):
    lines = wrap_lines(lines)
    pad = 24
    line_h = 24
    font = get_font(16)
    title_font = get_font(18, bold=True)

    n_lines = len(lines) + (2 if title else 0)
    height = pad * 2 + n_lines * line_h + 40  # +40 for title bar

    img = Image.new("RGB", (width, height), "#1e1e1e")
    draw = ImageDraw.Draw(img)

    # fake title bar
    draw.rectangle([0, 0, width, 34], fill="#323233")
    for i, color in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
        draw.ellipse([14 + i * 22, 11, 26 + i * 22, 23], fill=color)
    if title:
        draw.text((width / 2 - len(title) * 4, 8), title, font=title_font, fill="#dddddd")

    y = 34 + 16
    for line in lines:
        color = "#d4d4d4"
        if line.strip().startswith(("HTTP/1.1 2", "HTTP/1.1 201")):
            color = "#4ec9b0"
        elif line.strip().startswith("HTTP/1.1 4"):
            color = "#f44747"
        elif line.strip().startswith("==="):
            color = "#569cd6"
        draw.text((pad, y), line, font=font, fill=color)
        y += line_h

    img.save(out_path)
    print("wrote", out_path)


def read_lines(path):
    with open(path) as f:
        return [l.rstrip("\n") for l in f.readlines()]


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))

    render(
        read_lines(os.path.join(here, "products_demo.txt")),
        os.path.join(here, "screenshot_products_api.png"),
        title="API test -- GET /products",
    )
    render(
        read_lines(os.path.join(here, "users_routes.txt")),
        os.path.join(here, "screenshot_users_api.png"),
        title="API test -- POST/GET /users",
    )
    render(
        read_lines(os.path.join(here, "pgadmin_users_schema.txt")),
        os.path.join(here, "screenshot_db_users_schema.png"),
        title="psql -- \\d users (role column present)",
    )
    render(
        read_lines(os.path.join(here, "pgadmin_order_items_schema.txt"))
        + [""]
        + read_lines(os.path.join(here, "pgadmin_order_items_data.txt")),
        os.path.join(here, "screenshot_db_order_items.png"),
        title="psql -- order_items (many-to-many)",
    )
