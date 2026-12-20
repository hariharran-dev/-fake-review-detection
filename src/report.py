from io import BytesIO
from textwrap import wrap

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas

from .predict import predict_many


def create_pdf(texts, comparison):
    results = predict_many(texts)
    stream = BytesIO()
    pdf = Canvas(stream, pagesize=A4)
    pdf.setTitle("Review analysis")
    ink, blue, muted = "#182641", "#354BD5", "#52617A"
    labels = {"fake": "Generated", "real": "Original", "unknown": "Unscored"}

    def write(x, y, text, size=10, color=ink, bold=False):
        pdf.setFillColor(HexColor(color))
        pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        pdf.drawString(x, y, text)

    def header():
        write(36, 796, "Review check", 16, blue, True)
        write(405, 796, "LOGISTIC REGRESSION", 10, muted)
        write(36, 30, "Wording alone cannot establish authenticity or fraud.", 9, muted)
        write(510, 30, f"Page {pdf.getPageNumber()}", 9, muted)

    header()
    write(36, 745, f"Analysis of {len(results):,} review(s)", 23, ink, True)
    for i, (key, label) in enumerate(labels.items()):
        count = sum(r["label"] == key for r in results)
        write(36 + 175*i, 705, f"{label}   {count:,}", 13, blue, True)
    write(36, 658, "Model comparison", 15, ink, True)
    write(36, 636, f"Salminen dataset / {comparison['testing']:,} test reviews / Generated is the positive class", 10, muted)
    for x, name in zip([36, 230, 320, 410, 500], ["Classifier", "Accuracy", "Precision", "Recall", "F1"]):
        write(x, 608, name, 10, blue, True)
    for i, (name, scores) in enumerate(comparison["scores"].items()):
        y = 585 - 21*i
        write(36, y, name)
        for x, key in zip([230, 320, 410, 500], ["accuracy", "precision", "recall", "f1"]):
            write(x, y, f"{scores[key]:.2%}")
    write(36, 498, "Generated text scores", 15, ink, True)
    write(36, 476, "Scores are estimates. Excerpts use up to 180 characters. Use JSON for complete Unicode text.", 10, muted)
    y = 443
    for i, (text, result) in enumerate(zip(texts, results), 1):
        text = " ".join(text.split())
        excerpt = text[:180] + ("..." if len(text) > 180 else "")
        lines = wrap(excerpt.encode("cp1252", "replace").decode("cp1252"), width=60)
        if y - len(lines)*13 < 58:
            pdf.showPage()
            header()
            y = 750
        score = result["fake_score"]
        value = "" if score is None else f"  {score:.1%}"
        write(36, y, f"{i}. {labels[result['label']]}{value}", 11, blue, True)
        for line in lines:
            y -= 13
            write(36, y, line, 9)
        y -= 25
    pdf.save()
    stream.seek(0)
    return stream
