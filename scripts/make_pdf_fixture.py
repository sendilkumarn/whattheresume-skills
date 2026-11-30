#!/usr/bin/env python3
"""Regenerate the PDF resume fixture used by the resume-review evals.

    python3 -I scripts/make_pdf_fixture.py            # write the fixture
    python3 -I scripts/make_pdf_fixture.py --check     # fail if it is stale

The PDF path is the one path that skips extract_resume.py: the host's Read tool
renders the page so layout is judged as a recruiter sees it. That path needs a
fixture whose problems are *visual* — two columns, a sidebar, 7pt type, a wall
of unreadable text — because a text extraction would show none of them.

Stdlib only, and byte-deterministic: no creation date, no identifier, so the
committed fixture can be rebuilt and compared. Written by hand rather than with
a PDF library so the repository keeps its no-pip-install rule.
"""
from __future__ import annotations

import argparse
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIXTURE = ROOT / 'skills/resume-review/evals/files/rendered-resume.pdf'

PAGE = (612, 792)
REGULAR, BOLD = 'F1', 'F2'

# (font, size, x, y, text). Positions are PDF points from the bottom-left.
# Left column x=54, main column x=236: a real two-column page, which is the
# whole reason this fixture is a PDF.
LINES: list[tuple[str, float, float, float, str]] = [
    (BOLD, 16, 54, 742, 'DANA WHITFIELD'),
    (REGULAR, 8.5, 54, 728, 'dana.whitfield@example.com | (555) 0188 | Portland, OR | linkedin.com/in/danawhitfield'),

    (BOLD, 9, 54, 700, 'SKILLS'),
    *[(REGULAR, 7, 54, 688 - 9 * i, skill) for i, skill in enumerate([
        'Python', 'Django', 'PostgreSQL', 'Redis', 'Docker', 'Kubernetes',
        'AWS', 'Terraform', 'Git', 'Agile / Scrum', 'Communication',
        'Leadership', 'Problem solving', 'Microsoft Office', 'Fast learner',
    ])],

    (BOLD, 9, 54, 536, 'LANGUAGES'),
    (REGULAR, 7, 54, 524, 'English (native)'),
    (REGULAR, 7, 54, 515, 'Spanish (conversational)'),

    (BOLD, 11, 236, 700, 'EXPERIENCE'),
    (BOLD, 10, 236, 684, 'Senior Backend Engineer, Brightline Systems'),
    (REGULAR, 8.5, 236, 672, 'Mar 2021 - Jun 2024'),
    (REGULAR, 9.5, 236, 658, '- Responsible for the backend services that power the checkout flow.'),
    (REGULAR, 9.5, 236, 645, '- Helped improve performance across several key services.'),
    (REGULAR, 9.5, 236, 632, '- Cut p99 checkout latency from 2.4s to 310ms by replacing the pricing cache.'),
    (REGULAR, 9.5, 236, 619, '- Team player with excellent communication skills.'),

    (BOLD, 10, 236, 598, 'Backend Engineer, Corvus Data'),
    (REGULAR, 8.5, 236, 586, '2019-2021'),
    (REGULAR, 9.5, 236, 572, '- Worked on various projects using Python, Django and Postgres.'),
    (REGULAR, 9.5, 236, 559, '- Reduced AWS spend 38% by moving batch jobs off on-demand instances.'),
    (REGULAR, 9.5, 236, 546, '- Attended daily standups and sprint planning with the team.'),

    (BOLD, 11, 236, 522, 'EDUCATION'),
    (REGULAR, 9.5, 236, 508, 'B.S. Computer Science, Portland State University, 2019, GPA 3.4'),
    (REGULAR, 9.5, 236, 495, 'Coursework: Data Structures, Operating Systems, Discrete Mathematics'),

    (BOLD, 9, 54, 460, 'OBJECTIVE'),
    # A 7pt wall of text: unreadable on the rendered page, invisible to a text dump.
    *[(REGULAR, 7, 54, 448 - 8 * i, line) for i, line in enumerate([
        'Seeking a challenging position at a forward-thinking company where I can leverage my skills and experience to drive',
        'impactful results while continuing to grow professionally in a fast-paced, dynamic environment. I am a highly motivated',
        'self-starter and a team player who thrives on collaboration, takes ownership of outcomes, and is passionate about writing',
        'clean, maintainable code. Over the course of my career I have worked across the stack on a wide variety of projects and',
        'technologies, always with an eye toward business value and customer satisfaction, and I am now looking for the next step',
        'where I can take on broader responsibility and make a meaningful difference to a product that users love and depend on.',
    ])],

    (REGULAR, 7, 54, 70, 'References available upon request.'),
]


def escape(text: str) -> bytes:
    out = text.replace('\\', r'\\').replace('(', r'\(').replace(')', r'\)')
    return out.encode('ascii')


def content_stream() -> bytes:
    parts = [b'BT\n']
    for font, size, x, y, text in LINES:
        parts.append(b'/%s %s Tf\n' % (font.encode(), f'{size:g}'.encode()))
        parts.append(b'1 0 0 1 %s %s Tm\n' % (f'{x:g}'.encode(), f'{y:g}'.encode()))
        parts.append(b'(%s) Tj\n' % escape(text))
    parts.append(b'ET\n')
    return b''.join(parts)


def build() -> bytes:
    stream = content_stream()
    objects = [
        b'<< /Type /Catalog /Pages 2 0 R >>',
        b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
        b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d] /Resources '
        b'<< /Font << /F1 5 0 R /F2 6 0 R >> >> /Contents 4 0 R >>' % PAGE,
        b'<< /Length %d >>\nstream\n' % len(stream) + stream + b'endstream',
        b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>',
        b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>',
    ]
    pdf = bytearray(b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n')
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf += b'%d 0 obj\n' % number + body + b'\nendobj\n'
    start = len(pdf)
    pdf += b'xref\n0 %d\n' % (len(objects) + 1)
    pdf += b'0000000000 65535 f \n'
    for offset in offsets:
        pdf += b'%010d 00000 n \n' % offset
    # No /ID and no /CreationDate: the bytes must be reproducible.
    pdf += b'trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n' % (len(objects) + 1, start)
    return bytes(pdf)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='fail if the committed fixture is stale')
    args = parser.parse_args(argv[1:])
    expected = build()
    if args.check:
        if not FIXTURE.is_file() or FIXTURE.read_bytes() != expected:
            print(f'error: {FIXTURE.relative_to(ROOT)} is stale — run '
                  'python3 -I scripts/make_pdf_fixture.py', file=sys.stderr)
            return 1
        print(f'{FIXTURE.relative_to(ROOT)}: up to date')
        return 0
    FIXTURE.write_bytes(expected)
    print(f'Wrote {FIXTURE.relative_to(ROOT)} ({len(expected)} bytes)')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
