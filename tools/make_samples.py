#!/usr/bin/env python3
"""Makes the synthetic samples of demo/audio, demo/video and demo/pdf (no patient, no recording).

Usage: make_samples.py <output folder> [<ecg page.pdf>]
Needs numpy, ffmpeg (libx264, mpeg2video) and ps2pdf. The ECG page is the synthetic 12-lead ECG of demo/ecg exported by Weasis (wave:export).
"""
import struct, subprocess, sys, uuid
from pathlib import Path
import numpy as np

OUT = Path(sys.argv[1])
NS = uuid.UUID("6f3d5a52-4f0e-5b55-9a55-2f0c5e1d2027")
IMPL = "2.25.148263514935817211593273466370414252027"
uid = lambda name: "2.25." + str(uuid.uuid5(NS, name).int)
LONG = {b"OB", b"OW", b"SQ", b"UN", b"UT"}


def el(tag, vr, value):
    vr = vr.encode()
    if isinstance(value, str):
        value = value.encode("utf-8")
    elif isinstance(value, int):
        value = struct.pack("<H" if vr == b"US" else "<L", value)
    if len(value) % 2:
        value += b"\0" if vr in (b"UI", b"OB") else b" "
    head = struct.pack("<HH", tag >> 16, tag & 0xFFFF) + vr
    return head + (b"\0\0" + struct.pack("<L", len(value)) if vr in LONG else struct.pack("<H", len(value))) + value


def sq(tag, *items):
    return el(tag, "SQ", b"".join(struct.pack("<HHL", 0xFFFE, 0xE000, len(i)) + i for i in items))


def code(tag, value, scheme, meaning):
    return sq(tag, el(0x00080100, "SH", value) + el(0x00080102, "SH", scheme) + el(0x00080104, "LO", meaning))


def write(folder, sop_class, syntax, name, elements):
    """elements: {tag: encoded element}, written in tag order after the common attributes."""
    sop = uid(name)
    e = {
        0x00080005: el(0x00080005, "CS", "ISO_IR 192"),
        0x00080016: el(0x00080016, "UI", sop_class),
        0x00080018: el(0x00080018, "UI", sop),
        0x00080020: el(0x00080020, "DA", "20261217"),
        0x00080023: el(0x00080023, "DA", "20261217"),
        0x00080030: el(0x00080030, "TM", "120000"),
        0x00080033: el(0x00080033, "TM", "120000"),
        0x00080050: el(0x00080050, "SH", ""),
        0x00080070: el(0x00080070, "LO", "Weasis synthetic sample"),
        0x00080090: el(0x00080090, "PN", ""),
        0x00100030: el(0x00100030, "DA", ""),
        0x00100040: el(0x00100040, "CS", "O"),
        0x00200010: el(0x00200010, "SH", "1"),
        0x00200011: el(0x00200011, "IS", "1"),
        0x00200013: el(0x00200013, "IS", "1"),
    }
    e.update(elements)
    meta = (el(0x00020001, "OB", b"\0\1") + el(0x00020002, "UI", sop_class) + el(0x00020003, "UI", sop)
            + el(0x00020010, "UI", syntax) + el(0x00020012, "UI", IMPL))
    path = OUT / folder / sop
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\0" * 128 + b"DICM" + el(0x00020000, "UL", len(meta)) + meta + b"".join(e[t] for t in sorted(e)))
    print(path)


def ids(patient, pid, study, series, modality, study_text, series_text):
    return {
        0x00080060: el(0x00080060, "CS", modality),
        0x00081030: el(0x00081030, "LO", study_text),
        0x0008103E: el(0x0008103E, "LO", series_text),
        0x00100010: el(0x00100010, "PN", patient),
        0x00100020: el(0x00100020, "LO", pid),
        0x0020000D: el(0x0020000D, "UI", uid(study)),
        0x0020000E: el(0x0020000E, "UI", uid(series)),
    }


def audio():
    rate, beat = 8000, 0.5
    melody = [60, 64, 67, 72, 71, 67, 64, 67, 65, 69, 72, 77, 76, 72, 67, 71, 72, 67, 64, 60]
    t = np.arange(int(rate * beat)) / rate
    tone = lambda note: sum(np.sin(2 * np.pi * 440 * 2 ** ((note - 69) / 12) * k * t) / k ** 2 for k in (1, 2, 3))
    x = np.concatenate([tone(n) * np.minimum(t / 0.01, 1) * np.exp(-4 * t) for n in melody + [60, 60]])
    x = np.clip(x / np.abs(x).max() * 0.8, -1, 1)
    mag = np.minimum(np.abs(x) * 32635, 32635).astype(int) + 132
    exp = np.floor(np.log2(mag)).astype(int) - 7
    mu = (~((np.where(x < 0, 0x80, 0)) | (exp << 4) | ((mag >> (exp + 3)) & 0x0F)) & 0xFF).astype(np.uint8)
    channel = (el(0x003A0202, "IS", "1") + code(0x003A0208, "REF", "99WEASIS", "Synthetic sound") + el(0x003A0215, "DS", "0") + el(0x003A021A, "US", 8))
    group = (el(0x003A0004, "CS", "ORIGINAL") + el(0x003A0005, "US", 1) + el(0x003A0010, "UL", len(mu))
             + el(0x003A001A, "DS", str(rate)) + sq(0x003A0200, channel) + el(0x54001004, "US", 8)
             + el(0x54001006, "CS", "MB") + el(0x54001010, "OB", mu.tobytes()))
    e = ids("TEST^Audio", "test-audio", "audio-study", "audio-series", "AU", "Audio test (synthetic melody)", "Melody, 8 kHz mu-law")
    e[0x0008002A] = el(0x0008002A, "DT", "20261217120000")
    e[0x00400555] = sq(0x00400555)
    e[0x54000100] = sq(0x54000100, group)
    write("audio", "1.2.840.10008.5.1.4.1.1.9.4.1", "1.2.840.10008.1.2.1", "audio", e)


def video(name, w, h, rate, seconds, codec, ext, text, sop_class, syntax, number):
    film = OUT / f"{name}.{ext}"
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    label = (f"drawtext=fontfile={font}:text='Frame %{{eif\\:n+1\\:d}}':fontsize={h // 9}:fontcolor=white:box=1:"
             f"boxcolor=black@0.8:boxborderw=12:x=(w-tw)/2:y=h*0.72,"
             f"drawtext=fontfile={font}:text='{text}':fontsize={h // 18}:fontcolor=white:box=1:boxcolor=black@0.8:"
             f"boxborderw=8:x=(w-tw)/2:y=h*0.1")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=size={w}x{h}:rate={rate}:duration={seconds}",
                    "-f", "lavfi", "-i", f"aevalsrc=0.4*sin(2*PI*880*t)*lt(mod(t\\,1)\\,0.1):s=48000:d={seconds}",
                    "-vf", label, "-pix_fmt", "yuv420p", *codec, str(film)], check=True)
    data = film.read_bytes()
    data += b"\0" * (len(data) % 2)
    e = ids("TEST^Video", "videosample", "video-study", f"{name}-series", "XC", "Test videos (synthetic)", text)
    e[0x00200011] = el(0x00200011, "IS", str(number))
    e.update({
        0x00080008: el(0x00080008, "CS", "ORIGINAL\\PRIMARY"),
        0x0008002A: el(0x0008002A, "DT", "20261217120000"),
        0x00180040: el(0x00180040, "IS", str(rate)),
        0x00181063: el(0x00181063, "DS", f"{1000 / rate:.6g}"),
        0x00200020: el(0x00200020, "CS", ""),
        0x00280002: el(0x00280002, "US", 3),
        0x00280004: el(0x00280004, "CS", "YBR_PARTIAL_420"),
        0x00280006: el(0x00280006, "US", 0),
        0x00280008: el(0x00280008, "IS", str(rate * seconds)),
        0x00280009: struct.pack("<HH2sHHH", 0x0028, 0x0009, b"AT", 4, 0x0018, 0x1063),
        0x00280010: el(0x00280010, "US", h),
        0x00280011: el(0x00280011, "US", w),
        0x00280100: el(0x00280100, "US", 8),
        0x00280101: el(0x00280101, "US", 8),
        0x00280102: el(0x00280102, "US", 7),
        0x00280103: el(0x00280103, "US", 0),
        0x00282110: el(0x00282110, "CS", "01"),
        0x00282112: el(0x00282112, "DS", f"{w * h * 3 * rate * seconds / len(data):.4g}"),
        0x00282114: el(0x00282114, "CS", "ISO_13818_2" if "mpeg2" in name else "ISO_14496_10"),
        0x00400555: sq(0x00400555),
        0x7FE00010: struct.pack("<HH2sHL", 0x7FE0, 0x0010, b"OB", 0, 0xFFFFFFFF) + struct.pack("<HHL", 0xFFFE, 0xE000, 0)
                    + struct.pack("<HHL", 0xFFFE, 0xE000, len(data)) + data + struct.pack("<HHL", 0xFFFE, 0xE0DD, 0),
    })
    write("video", sop_class, syntax, name, e)
    film.unlink()


PAGE = [
    ("Helvetica-Bold", 24, "Encapsulated PDF"),
    ("Helvetica", 11, "Weasis sample"),
    ("", 0, ""),
    ("Helvetica", 11, "This page is a PDF document stored in a DICOM object, the way a department sends a report"),
    ("Helvetica", 11, "to an archive. It was made for the demonstration page of Weasis: it describes no patient and"),
    ("Helvetica", 11, "no examination."),
    ("", 0, ""),
    ("Helvetica-Bold", 14, "What to check"),
    ("Helvetica", 11, "1.  The document opens from the explorer, in the PDF reader of the system."),
    ("Helvetica", 11, "2.  Its text can be selected, searched and printed."),
    ("Helvetica", 11, "3.  The study holds no image, and the explorer shows a document instead of a picture."),
    ("", 0, ""),
    ("Helvetica-Bold", 14, "The object"),
    ("Helvetica", 11, "SOP class: Encapsulated PDF Storage"),
    ("Helvetica", 11, "Patient: TEST^PDF"),
    ("Helvetica", 11, "License: CC0 1.0"),
]


def text_page():
    y, lines = 770, ["%!PS", "[ /Title (Encapsulated PDF) /DOCINFO pdfmark"]
    for font, size, text in PAGE:
        y -= size * 1.5 or 14
        if text:
            lines.append(f"/{font} {size} scalefont setfont 64 {y} moveto ({text}) show".replace("/" + font, f"/{font} findfont"))
    page = "\n".join(lines + ["showpage"]).encode()
    return subprocess.run(["ps2pdf", "-sPAPERSIZE=a4", "-", "-"], input=page, capture_output=True, check=True).stdout


def pdf(name, title, number, data, modality):
    e = ids("TEST^PDF", "test-pdf", f"{name}-study", f"{name}-series", modality, title, title)
    e.update({
        0x0008002A: el(0x0008002A, "DT", "20261217120000"),
        0x00080064: el(0x00080064, "CS", "WSD"),
        0x00200010: el(0x00200010, "SH", str(number)),
        0x00280301: el(0x00280301, "CS", "NO"),
        0x00420010: el(0x00420010, "ST", title),
        0x0040A043: sq(0x0040A043),
        0x00420012: el(0x00420012, "LO", "application/pdf"),
        0x00420011: el(0x00420011, "OB", data),
    })
    write("pdf", "1.2.840.10008.5.1.4.1.1.104.1", "1.2.840.10008.1.2.1", name, e)


audio()
video("video-h264", 1280, 720, 30, 15, ["-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-g", "30", "-b:v", "3M", "-c:a", "aac",
      "-movflags", "+faststart"], "mp4", "H.264 1280 x 720, 30 fps", "1.2.840.10008.5.1.4.1.1.77.1.4.1", "1.2.840.10008.1.2.4.103", 1)
video("video-mpeg2", 720, 576, 25, 15, ["-c:v", "mpeg2video", "-profile:v", "4", "-level:v", "8", "-b:v", "4M", "-maxrate", "8M", "-bufsize", "1835k",
      "-g", "12", "-c:a", "mp2", "-b:a", "192k", "-f", "vob"], "mpg", "MPEG-2 720 x 576, 25 fps", "1.2.840.10008.5.1.4.1.1.77.1.4.1",
      "1.2.840.10008.1.2.4.100", 2)
pdf("pdf-text", "Encapsulated PDF", 1, text_page(), "DOC")
if len(sys.argv) > 2:
    pdf("pdf-ecg", "ECG in PDF", 2, Path(sys.argv[2]).read_bytes(), "DOC")
