import fitz, os, re
src = r'C:\Users\leogu\Downloads'
out = r'D:\DSH\UWOEngineerY1\extracted'
os.makedirs(out, exist_ok=True)
files = [
    'ES1036a_unit 1_Course overview_ALH.pdf',
    'ES1036a_unit2_computerSystems1_ALH.pdf',
    'ES1036a_unit2_computerSystems2_ALH.pdf',
    'ES1036a_unit 3_Java Fundamentals-Part1-PresentationVersion.pdf',
    'ES1036a_unit 3_Java Fundamentals-Part2_forPresentation.pdf',
    'ES1036a_unit4_GettingStartedWithObjects.pdf',
    'ES1036a_unit4_GettingStartedWithObjects_part2.pdf',
    'ES1036a_unit 5_Decision Structures_part1.pdf',
    'ES1036a_unit 5_Decision Structures_part2.pdf',
    'ES1036a_unit 6_Loops.pdf',
    'ES1036a_unit_7_Methods_final.pdf',
    'ES1036a_unit 8_Arrays_part1_final.pdf',
    'ES1036a_unit 8_Arrays_part2_final.pdf',
    'ES1036a_unit_9_ClassesAndObjects_part1_final.pdf',
    'ES1036a_unit_9_ClassesAndObjects_part2_final.pdf',
    'ES1036a_unit_10_ClassesAndObjects_newversion.pdf',
    'ES1036a_unit_11_Inheritance_final.pdf',
    'ES1036a-Final-Exam-2019.pdf',
    'ES1036a-Final-Exam-2020.pdf',
    'ES1036a-Final-Exam-2021-online.pdf',
    'ES1036 Final Practice Exam.pdf',
    'ES1036_Practice_Classes.pdf',
]
for i, f in enumerate(files, 1):
    d = fitz.open(os.path.join(src, f))
    lines = []
    for n, p in enumerate(d, 1):
        lines.append(f'\n===== PAGE {n} =====\n')
        lines.append(p.get_text('text', sort=True))
    txt = ''.join(lines)
    base = re.sub(r'[^A-Za-z0-9]+', '_', f.rsplit('.', 1)[0]).strip('_')
    name = f'{i:02d}_{base}.txt'
    open(os.path.join(out, name), 'w', encoding='utf-8').write(txt)
    print(name, len(txt), 'chars')
