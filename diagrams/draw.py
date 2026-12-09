"""Regenerate the editable vector diagrams using only the Python standard library."""
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
ATTRIBUTES = {
    "Department": ["department_id", "department_name"],
    "Student": ["student_id", "usn", "student_name", "email", "semester", "department_id"],
    "Student_Profile": ["student_id", "phone_number", "date_of_birth", "address"],
    "Venue": ["venue_id", "venue_name", "location", "capacity"],
    "Event": ["event_id", "event_name", "event_type", "event_date", "department_id", "venue_id", "max_participants"],
    "Registration": ["registration_id", "student_id", "event_id", "registration_date", "attendance_status"],
    "Certificate": ["certificate_id", "registration_id", "certificate_number", "issue_date"],
}
FOREIGN = {
    ("Student", 5): "Department", ("Student_Profile", 0): "Student",
    ("Event", 4): "Department", ("Event", 5): "Venue",
    ("Registration", 1): "Student", ("Registration", 2): "Event",
    ("Certificate", 1): "Registration",
}
UNIQUE = {("Department", 1), ("Student", 1), ("Certificate", 1), ("Certificate", 2)}
INK = "#173d36"
LINE = "#57766c"


def text(x, y, value, size=16, bold=False, extra=""):
    weight = "bold" if bold else "normal"
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" {extra}>{escape(value)}</text>'


def rect(x, y, w, h, fill="white", stroke=LINE):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}"/>'


def points(path):
    return " ".join(f"{x},{y}" for x, y in path)


def polyline(path, color=LINE, extra=""):
    return f'<polyline points="{points(path)}" fill="none" stroke="{color}" stroke-width="2" {extra}/>'


def save(name, width, height, content):
    (HERE / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
        f'<rect width="100%" height="100%" fill="white"/>'
        f'<g font-family="Arial,sans-serif" fill="{INK}">{content}</g></svg>\n'
    )


def chen():
    nodes = {
        "Department": (418, 144),
        "Venue": (850, 145),
        "Student": (233, 410),
        "Event": (850, 412),
        "Student_Profile": (233, 737),
        "Registration": (560, 737),
        "Certificate": (902, 737),
    }
    attrs = {
        "Department": [(355,78),(523,79)],
        "Venue": [(676,96),(771,65),(939,70),(1025,125)],
        "Student": [(76,288),(88,334),(79,382),(76,430),(81,478),(101,526)],
        "Event": [(1025,231),(1092,280),(1111,332),(1111,387),(1111,440),(1111,491),(1089,542)],
        "Student_Profile": [(92,641),(77,690),(84,795),(115,848)],
        "Registration": [(350,849),(425,896),(573,920),(711,898),(766,846)],
        "Certificate": [(1102,642),(1110,702),(1110,765),(1100,830)],
    }
    links = [
        ("Department", "Enrolls", "Student", (300,249), "(0,N)", "(1,1)", (360,182),(242,345)),
        ("Department", "Organizes", "Event", (578,249), "(0,N)", "(1,1)", (481,173),(775,353)),
        ("Venue", "Hosts", "Event", (850,268), "(0,N)", "(1,1)", (865,193),(865,352)),
        ("Student", "Has profile", "Student_Profile", (233,567), "(0,1)", "(1,1)", (246,470),(246,682)),
        ("Student", "Makes", "Registration", (381,566), "(0,N)", "(1,1)", (275,460),(514,678)),
        ("Event", "Receives", "Registration", (688,566), "(0,N)", "(1,1)", (783,460),(581,673)),
        ("Registration", "Earns", "Certificate", (732,737), "(0,1)", "(1,1)", (634,722),(809,722)),
    ]
    body = text(50, 38, "College Event Registration · Chen ER diagram", 25, True)
    centered = 'text-anchor="middle"'
    for name,(x,y) in nodes.items():
        for i, ((ax, ay), attr) in enumerate(zip(attrs[name], ATTRIBUTES[name])):
            rx = max(42, len(attr)*4.15+7)
            body += polyline([(x,y),(ax,ay)], "#81988e")
            body += f'<ellipse cx="{ax}" cy="{ay}" rx="{rx}" ry="17" fill="white" stroke="{LINE}"/>'
            body += text(ax,ay+4,attr,13,False,centered)
            if i == 0:
                half = len(attr)*3.45
                body += polyline([(ax-half,ay+7),(ax+half,ay+7)], INK)
    for source, label, target, (x,y), start, end, start_at, end_at in links:
        a, b = nodes[source], nodes[target]
        w = 52 if label == "Has profile" else 46
        body += polyline([a,(x,y),b])
        body += f'<polygon points="{points([(x-w,y),(x,y-27),(x+w,y),(x,y+27)])}" fill="#f0f6f2" stroke="{LINE}"/>'
        body += text(x,y+5,label,14,True,centered)
        for (lx,ly), card in ((start_at,start),(end_at,end)):
            body += rect(lx-4,ly-13,43,17,"white","none")
            body += text(lx,ly,card,13,True)
    for name,(x,y) in nodes.items():
        body += rect(x-67,y-18,134,36,"#dceee3")
        body += text(x,y+5,name,16,True,centered)
    body += text(50,969,"Rectangle = entity     Diamond = relationship     Oval = attribute     Underline = primary key",15)
    body += text(50,993,"(min,max) gives relationship participation per entity instance. Registration resolves Student–Event M:N.",15)
    save("er", 1208, 1012, body)


def relational():
    order = ["Department", "Venue", "Student", "Event", "Student_Profile", "Registration", "Certificate"]
    body = text(32, 43, "College Event Registration · Relational schema", 24, True)
    cells = {}
    for row, name in enumerate(order):
        y = 100 + row * 102
        x = 244
        body += text(32, y + 21, name, 17, True)
        for i, attribute in enumerate(ATTRIBUTES[name]):
            w = max(103, 13 + 8 * len(attribute))
            body += rect(x, y, w, 50, "#e1f1e8" if i == 0 else "white")
            body += text(x + w / 2, y + 20, attribute, 14, i == 0,
                         'text-anchor="middle"' + (' text-decoration="underline"' if i == 0 else ""))
            if i == 0:
                center = x + w / 2
                half = 3.5 * len(attribute)
                body += polyline([(center-half,y+23),(center+half,y+23)], INK)
            keys = [key for key, condition in (
                ("FK", (name, i) in FOREIGN), ("UQ", (name, i) in UNIQUE),
                ("UQ pair", name == "Registration" and i in (1, 2)),
            ) if condition]
            if keys:
                body += text(x + w / 2, y + 39, " / ".join(keys), 12, False, 'text-anchor="middle"')
            cells[name, i] = (x + w / 2, y)
            x += w
    for lane, ((name, i), parent) in enumerate(FOREIGN.items()):
        x, y = cells[name, i]
        px, py = cells[parent, 0]
        reroute = 234 - 9 * lane
        tip = px - 20 + 7 * lane
        body += polyline([(x,y),(x,y-17-5*(lane%3)),(reroute,y-17-5*(lane%3)),
                          (reroute,py+63+4*(lane%3)),(px-20+7*lane,py+63+4*(lane%3)),
                          (tip,py+52)])
        body += f'<polygon points="{tip},{py+50} {tip-4},{py+57} {tip+4},{py+57}" fill="{LINE}"/>'
    body += text(32, 795, "Underlined attribute = primary key     FK = foreign key     UQ = unique candidate key", 15)
    body += text(32, 820, "Arrows run from foreign keys to referenced primary keys. The UQ pair is one composite key.", 15)
    save("schema", 1104, 850, body)


if __name__ == "__main__":
    chen()
    relational()
