"""Cut the two raw screen recordings into captioned demo videos.

Run:  .venv\\Scripts\\python scripts\\edit_videos.py
Needs ffmpeg on PATH (or FFMPEG env var). Output goes to D:\\x\\videos_edited (not in the repo).
"""
import os
import shutil
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

FFMPEG = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or (
    r"C:\Users\pc\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe")
RAW = r"C:\Users\pc\Videos\NVIDIA\Desktop"
A = os.path.join(RAW, "Desktop 2026.12.15 - 12.47.08.03.mp4")   # log in + administration
B = os.path.join(RAW, "Desktop 2026.12.15 - 12.50.56.04.mp4")   # student + staff queue
OUT = r"D:\x\videos_edited"
WORK = os.path.join(OUT, "_work")

W, H, FPS = 1920, 1080, 30
CW, CH = 930, 950            # browser window crop
VX, VY, VH = 60, 40, 1000    # where the crop is placed, and its height
NAVY1, NAVY2 = (12, 38, 74), (27, 76, 138)
TEAL = (27, 166, 184)

F = lambda name, size: ImageFont.truetype("C:/Windows/Fonts/" + name, size)
TEAM = ("Sameh Hassan Rafet  •  Yassin Amr Kotb  •  Yousef Mohamed Sayed\n"
        "Youssef Mohsen Khairy  •  Khaled Tokal Ali  •  Yassin Zakaria Farouk")

# (source, start s, end s, speed, crop x, crop y, test id, title, body, expected)
PART1 = ("Part 1 – Log in and Administration", [
    (A, 7.0, 14.8, 1.0, 628, 58, "TC-03", "Wrong password",
     "The student types a wrong password and clicks Log in.",
     ["Login is refused", "One generic message: “Invalid e-mail or password.”"]),
    (A, 14.8, 23.0, 2.0, 628, 58, "TC-01", "Correct log in",
     "The student enters the right password (shown at 2× speed).",
     ["Session starts", "Student goes to their own home page"]),
    (A, 25.0, 30.5, 1.0, 628, 58, "TC-01 / TC-11", "Student home page",
     "“Welcome, Yassin Amr.” Only open services are listed, each with its waiting count.",
     ["Closed IT Help Desk is not offered", "One ticket at a time"]),
    (A, 52.0, 54.8, 1.0, 407, 128, "TC-06", "Log out",
     "The student clicks Log out.",
     ["Session is cleared", "“You have been logged out.”"]),
    (A, 62.2, 68.4, 2.0, 407, 128, "TC-02", "Administrator logs in",
     "admin@usqms.edu logs in (2× speed).",
     ["Admin goes to the Administration dashboard"]),
    (A, 71.0, 76.0, 1.0, 407, 128, "M4 / M5", "Administration dashboard",
     "Open services 3 / 4, 2 staff accounts, 5 students, tickets today and waiting now.",
     ["Links to Services and Staff management"]),
    (A, 76.5, 90.0, 1.0, 407, 128, "TC-41 / TC-42", "Manage staff",
     "Karim Hassan is Deactivated. The admin edits his account, keeps his four "
     "assigned services and turns “Account is active” back on.",
     ["“Staff account updated.”", "Karim is Active again"]),
    (A, 94.0, 100.4, 1.0, 407, 128, "TC-38", "Services list",
     "IT Help Desk is Closed: students cannot join it, but tickets already waiting are kept.",
     ["Status, staff and waiting count per service"]),
    (A, 103.0, 107.2, 1.0, 407, 128, "TC-37", "Re-open a service",
     "The admin edits IT Help Desk and ticks “Open for new tickets”.",
     ["“Service updated.”", "IT Help Desk is Open again"]),
])

PART2 = ("Part 2 – Student Queue and Staff Operations", [
    (B, 0.0, 5.6, 1.0, 404, 65, "TC-12", "Student joins a queue",
     "IT Help Desk is open again, so the student can join it.",
     ["Ticket 001 created", "Status Waiting, 0 tickets ahead"]),
    (B, 11.0, 17.6, 2.0, 487, 42, "TC-02", "Staff logs in",
     "In a second window, staff member karim.staff@usqms.edu logs in (2× speed).",
     ["Staff goes to “My queues”"]),
    (B, 19.6, 25.6, 1.0, 487, 42, "TC-26", "Staff sees assigned queues",
     "Only the services Karim is assigned to are shown. He opens IT Help Desk.",
     ["Ticket 001 (Yasin Amr) is in the waiting list"]),
    (B, 25.6, 34.0, 1.0, 487, 42, "TC-27 / TC-30", "Call next, then Complete",
     "Call next takes the oldest Waiting ticket. The student is served and the staff clicks Complete.",
     ["“Now serving ticket 001”", "“Ticket 001 marked as completed.”"]),
    (B, 36.5, 40.0, 1.0, 404, 65, "TC-34", "Student sees the result",
     "The student's page updates by itself.",
     ["“Your last ticket today, 001 for IT Help Desk, is Completed.”"]),
    (B, 40.0, 48.0, 1.0, 404, 65, "TC-12 / TC-13", "Join another queue",
     "The ticket is finished, so the student may join again – this time the Finance Office.",
     ["Ticket 001 for Finance Office", "Numbers are counted per service"]),
    (B, 50.0, 66.0, 1.0, 487, 42, "TC-31", "Call next, then Skip",
     "The student does not come to the counter. Staff calls ticket 001 and clicks Skip, "
     "then confirms.",
     ["Confirmation before skipping", "“Ticket 001 skipped.”"]),
    (B, 68.0, 73.5, 1.0, 404, 65, "TC-31", "Student sees Skipped",
     "The student is told the ticket was skipped and can browse services to rejoin.",
     ["“… 001 for Finance Office, is Skipped.”"]),
])


def gradient():
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip(NAVY1, NAVY2)))
    return im


def wrap(d, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines


def panel(part, i, n, tc, title, body, expected, path):
    im = gradient()
    d = ImageDraw.Draw(im)
    vw = round(CW * VH / CH)
    d.rounded_rectangle([VX - 8, VY - 8, VX + vw + 8, VY + VH + 8], 14, fill=(255, 255, 255))
    x0, wpan = VX + vw + 70, W - (VX + vw + 70) - 60
    d.text((x0, 70), "USQMS DEMO", font=F("calibrib.ttf", 30), fill=(150, 190, 235))
    d.text((x0, 108), part, font=F("calibri.ttf", 30), fill=(210, 225, 245))
    # progress dots
    for k in range(n):
        cx = x0 + 10 + k * 34
        d.ellipse([cx - 9, 170, cx + 9, 188], fill=TEAL if k == i else (70, 105, 150))
    d.text((x0, 200), f"Step {i + 1} of {n}", font=F("calibri.ttf", 26), fill=(170, 195, 225))
    fb = F("calibrib.ttf", 34)
    tw = d.textlength(tc, font=fb)
    d.rounded_rectangle([x0, 270, x0 + tw + 36, 322], 10, fill=TEAL)
    d.text((x0 + 18, 276), tc, font=fb, fill="white")
    y = 350
    for line in wrap(d, title, F("calibrib.ttf", 62), wpan):
        d.text((x0, y), line, font=F("calibrib.ttf", 62), fill="white"); y += 72
    y += 20
    for line in wrap(d, body, F("calibri.ttf", 36), wpan):
        d.text((x0, y), line, font=F("calibri.ttf", 36), fill=(225, 235, 248)); y += 46
    y += 34
    d.text((x0, y), "EXPECTED RESULT", font=F("calibrib.ttf", 26), fill=(150, 190, 235)); y += 44
    fe = F("calibrib.ttf", 34)
    for e in expected:
        lines = wrap(d, e, fe, wpan - 52)
        d.ellipse([x0, y + 4, x0 + 32, y + 36], fill=(46, 158, 91))
        d.line([(x0 + 8, y + 21), (x0 + 14, y + 28), (x0 + 25, y + 12)], fill="white", width=4)
        for ln in lines:
            d.text((x0 + 48, y), ln, font=fe, fill="white"); y += 42
        y += 14
    d.text((x0, H - 70), "University Student Queue Management System", font=F("calibri.ttf", 24),
           fill=(150, 180, 215))
    im.save(path)


def card(lines, path):
    im = gradient()
    d = ImageDraw.Draw(im)
    y = 330
    for text, font, fill in lines:
        for ln in text.split("\n"):
            tw = d.textlength(ln, font=font)
            d.text(((W - tw) / 2, y), ln, font=font, fill=fill)
            y += font.size + 18
        y += 24
    im.save(path)


def run(args):
    r = subprocess.run([FFMPEG, "-v", "error", "-y"] + args)
    if r.returncode:
        sys.exit("ffmpeg failed")


def still(png, secs, out):
    run(["-loop", "1", "-framerate", str(FPS), "-t", str(secs), "-i", png, "-vf",
         f"fade=in:st=0:d=0.4,fade=out:st={secs - 0.4}:d=0.4,format=yuv420p",
         "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-r", str(FPS), out])


def segment(src, t0, t1, speed, x, y, png, out):
    dur = (t1 - t0) / speed
    f = (f"[1:v]crop={CW}:{CH}:{x}:{y},scale=-2:{VH}:flags=lanczos,"
         f"setpts=(PTS-STARTPTS)/{speed},fps={FPS}[v];"
         f"[0:v][v]overlay={VX}:{VY}:shortest=1,"
         f"fade=in:st=0:d=0.25,fade=out:st={max(0, dur - 0.25):.3f}:d=0.25,format=yuv420p")
    run(["-loop", "1", "-framerate", str(FPS), "-i", png, "-ss", str(t0), "-t", str(t1 - t0),
         "-i", src, "-filter_complex", f, "-an", "-c:v", "libx264", "-crf", "18",
         "-preset", "medium", "-r", str(FPS), out])


def build(num, part, segs):
    files = []
    intro = os.path.join(WORK, f"p{num}_intro.png")
    card([("USQMS", F("calibrib.ttf", 110), (255, 255, 255)),
          ("University Student Queue Management System", F("calibri.ttf", 44), (210, 225, 245)),
          (f"Demo {part}", F("calibrib.ttf", 52), (120, 210, 225)),
          (TEAM, F("calibri.ttf", 30), (170, 195, 225))], intro)
    files.append(os.path.join(WORK, f"p{num}_00.mp4")); still(intro, 3.5, files[-1])
    for i, (src, t0, t1, sp, x, y, tc, title, body, exp) in enumerate(segs):
        png = os.path.join(WORK, f"p{num}_{i + 1:02d}.png")
        panel(part, i, len(segs), tc, title, body, exp, png)
        files.append(os.path.join(WORK, f"p{num}_{i + 1:02d}.mp4"))
        segment(src, t0, t1, sp, x, y, png, files[-1])
        print(f"  part {num} step {i + 1}/{len(segs)}: {tc} {title}")
    outro = os.path.join(WORK, f"p{num}_outro.png")
    card([("All steps passed", F("calibrib.ttf", 80), (255, 255, 255)),
          ("42 automated tests also pass (pytest)", F("calibri.ttf", 40), (210, 225, 245)),
          ("github.com/ya2seen/Software-Engineer", F("calibri.ttf", 34), (120, 210, 225))], outro)
    files.append(os.path.join(WORK, f"p{num}_99.mp4")); still(outro, 3.0, files[-1])
    lst = os.path.join(WORK, f"p{num}.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{p.replace(os.sep, '/')}'\n" for p in files)
    name = os.path.join(OUT, f"USQMS_Demo_Part{num}_" +
                        ("Login_and_Admin" if num == 1 else "Student_and_Staff") + ".mp4")
    run(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", name])
    print("wrote", name)


if __name__ == "__main__":
    os.makedirs(WORK, exist_ok=True)
    only = sys.argv[1:] or ["1", "2"]
    if "1" in only:
        build(1, *PART1)
    if "2" in only:
        build(2, *PART2)
