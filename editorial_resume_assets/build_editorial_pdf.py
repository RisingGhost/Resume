from pathlib import Path

from PIL import Image, ImageEnhance
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "Daniil_Boriskov_ML_editorial.pdf"
PHOTO_SRC = ROOT / "portrait_source.jpg"
PHOTO_OUT = ROOT / "portrait_editorial_neutral.jpg"

W, H = A4

PAPER = colors.HexColor("#fbfaf7")
INK = colors.HexColor("#292522")
MUTED = colors.HexColor("#625a52")
SOFT = colors.HexColor("#f1ece5")
LINE = colors.HexColor("#a79a8c")
ACCENT = colors.HexColor("#8b3f32")

MARGIN_X = 16 * mm
LEFT_W = 66 * mm
GAP = 8 * mm
MAIN_X = MARGIN_X + LEFT_W + GAP
MAIN_W = W - MAIN_X - MARGIN_X
TOP = H - 17 * mm
BOTTOM = 15 * mm


def register_fonts():
    pdfmetrics.registerFont(TTFont("Arial", "/System/Library/Fonts/Supplemental/Arial.ttf"))
    pdfmetrics.registerFont(TTFont("Arial-Bold", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"))
    pdfmetrics.registerFont(TTFont("Trebuchet", "/System/Library/Fonts/Supplemental/Trebuchet MS.ttf"))
    pdfmetrics.registerFont(TTFont("Trebuchet-Bold", "/System/Library/Fonts/Supplemental/Trebuchet MS Bold.ttf"))
    pdfmetrics.registerFont(TTFont("ArialUnicode", "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"))


def prepare_photo():
    img = Image.open(PHOTO_SRC).convert("RGB")
    w, h = img.size
    target_ratio = 3 / 4
    current_ratio = w / h

    if current_ratio > target_ratio:
        new_w = int(h * target_ratio)
        left = int((w - new_w) * 0.54)
        crop = img.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target_ratio)
        top = int((h - new_h) * 0.20)
        crop = img.crop((0, top, w, top + new_h))

    crop = ImageEnhance.Color(crop).enhance(0.55)
    crop = ImageEnhance.Contrast(crop).enhance(0.98)
    crop = ImageEnhance.Brightness(crop).enhance(1.02)
    crop.save(PHOTO_OUT, quality=94)


def style(name, font="Arial", size=8, leading=10, color=INK, **kwargs):
    return ParagraphStyle(name, fontName=font, fontSize=size, leading=leading, textColor=color, **kwargs)


BODY = style("body", size=9.25, leading=11.15)
BODY_TIGHT = style("body-tight", size=9.45, leading=11.0)
SIDE = style("side", size=8.65, leading=10.25)
BACKGROUND = style("background", size=8.45, leading=10.35)
SMALL = style("small", size=7.5, leading=8.8, color=MUTED)
META = style("meta", font="Arial-Bold", size=8.25, leading=9.55, color=ACCENT)
BULLET = style("bullet", size=8.65, leading=10.2, leftIndent=8.6, firstLineIndent=-6.2, bulletIndent=0)
BULLET_TIGHT = style("bullet-tight", size=8.75, leading=10.25, leftIndent=8.6, firstLineIndent=-6.2, bulletIndent=0)


def para(c, text, x, y, width, ps=BODY, after=0):
    p = Paragraph(text, ps)
    _, h = p.wrap(width, 2000)
    p.drawOn(c, x, y - h)
    return y - h - after


def bullet(c, text, x, y, width, ps=BULLET_TIGHT, after=1.8):
    p = Paragraph(text, ps, bulletText="•")
    _, h = p.wrap(width, 2000)
    p.drawOn(c, x, y - h)
    return y - h - after


def text_width(text, font, size):
    return pdfmetrics.stringWidth(text, font, size)


def stack_item(c, title, lines, x, y, width, after=6.7, title_size=9.85, value_size=9.7, line_gap=11.0):
    c.setFont("Arial-Bold", title_size)
    c.setFillColor(ACCENT)
    c.drawString(x, y, title)

    first_width = pdfmetrics.stringWidth(lines[0], "Arial", value_size)
    value_y = y - 12.5
    c.setFont("Arial", value_size)
    c.setFillColor(INK)
    for idx, line in enumerate(lines):
        line_width = pdfmetrics.stringWidth(line, "Arial", value_size)
        line_x = x if idx == 0 else x + max((first_width - line_width) / 2, 0)
        c.drawString(line_x, value_y - idx * line_gap, line)
    last_line_y = value_y - (len(lines) - 1) * line_gap
    return last_line_y - value_size - after


def section(c, title, x, y, width):
    c.setFont("Arial-Bold", 12.2)
    c.setFillColor(INK)
    c.drawString(x, y, title)
    c.setStrokeColor(LINE)
    c.setLineWidth(0.75)
    c.line(x, y - 4.6, x + width, y - 4.6)
    return y - 22.5


def project_title(c, text, x, y, size=10.8):
    c.setFont("Arial-Bold", size)
    c.setFillColor(INK)
    c.drawString(x, y, text)
    return y - size - 4


def page_base(c):
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(ACCENT)
    c.rect(0, 0, 5.5 * mm, H, fill=1, stroke=0)


def icon_phone(c, x, y):
    p = c.beginPath()
    p.moveTo(x + 1.5, y + 7.0)
    p.curveTo(x + 2.3, y + 3.2, x + 5.8, y - 0.2, x + 9.2, y - 0.8)
    p.curveTo(x + 10.7, y - 1.0, x + 11.7, y + 0.5, x + 10.7, y + 1.6)
    p.lineTo(x + 9.2, y + 3.2)
    p.curveTo(x + 8.6, y + 3.8, x + 7.7, y + 3.5, x + 6.7, y + 2.7)
    p.curveTo(x + 5.6, y + 3.4, x + 4.5, y + 4.5, x + 3.8, y + 5.9)
    p.lineTo(x + 5.0, y + 7.4)
    p.curveTo(x + 5.9, y + 8.6, x + 4.5, y + 9.8, x + 3.0, y + 9.0)
    c.drawPath(p, stroke=1, fill=0)


def icon_mail(c, x, y):
    c.rect(x + 1.2, y + 0.6, 10.3, 7.2, stroke=1, fill=0)
    c.line(x + 1.4, y + 7.6, x + 6.4, y + 3.7)
    c.line(x + 11.3, y + 7.6, x + 6.4, y + 3.7)
    c.line(x + 1.4, y + 0.8, x + 5.0, y + 4.3)
    c.line(x + 11.3, y + 0.8, x + 7.8, y + 4.3)


def icon_telegram(c, x, y):
    p = c.beginPath()
    p.moveTo(x + 0.8, y + 4.3)
    p.lineTo(x + 12.2, y + 8.9)
    p.lineTo(x + 9.7, y + 0.1)
    p.lineTo(x + 6.5, y + 3.1)
    p.lineTo(x + 4.5, y + 1.5)
    p.lineTo(x + 4.9, y + 4.0)
    p.close()
    c.drawPath(p, stroke=1, fill=0)
    c.line(x + 4.9, y + 4.0, x + 9.3, y + 7.3)


def icon_github(c, x, y):
    c.setFont("Arial-Bold", 7.7)
    c.setFillColor(ACCENT)
    c.drawString(x, y + 1.0, "GitHub")


def draw_contact(c, icon, text, x, y):
    c.setStrokeColor(ACCENT)
    c.setFillColor(ACCENT)
    c.setLineWidth(1.0)
    if icon == "telegram":
        icon_telegram(c, x, y - 0.6)
    elif icon == "phone":
        icon_phone(c, x, y - 0.7)
    elif icon == "mail":
        icon_mail(c, x, y - 0.6)
    elif icon == "github":
        icon_github(c, x, y - 0.4)
    c.setFillColor(INK)
    c.setFont("Arial", 8.6)
    text_x = x + 32.0 if icon == "github" else x + 15.0
    c.drawString(text_x, y, text)
    return text_x, y


def draw_photo(c, x, y, width, height):
    c.drawImage(str(PHOTO_OUT), x, y, width, height, preserveAspectRatio=False, mask="auto")
    c.setStrokeColor(LINE)
    c.setLineWidth(0.7)
    c.rect(x, y, width, height, fill=0, stroke=1)


def page_one_header(c):
    left_x = MARGIN_X
    right_x = MAIN_X
    right_w = MAIN_W

    c.setFont("Arial-Bold", 22.5)
    c.setFillColor(INK)
    c.drawString(left_x, TOP, "Борисков Даниил")

    c.setFont("Arial", 11.0)
    c.setFillColor(MUTED)
    c.drawString(left_x, TOP - 22, "Data Scientist / ML-инженер")

    draw_photo(c, left_x, TOP - 252, 57 * mm, 76 * mm)

    contact_y = TOP + 9
    draw_contact(c, "telegram", "@RisingGhost", right_x, contact_y)
    draw_contact(c, "phone", "+7 958 500-63-64", right_x + 52 * mm, contact_y)
    contact_y -= 15.5
    draw_contact(c, "mail", "daniil.boriskov@yandex.ru", right_x, contact_y)
    gh_x, gh_y = draw_contact(c, "github", "github.com/RisingGhost", right_x + 52 * mm, contact_y)
    gh_text = "github.com/RisingGhost"
    c.linkURL("https://github.com/RisingGhost", (gh_x, gh_y - 1.4, gh_x + text_width(gh_text, "Arial", 8.6), gh_y + 8.2), relative=0, thickness=0)

    y = section(c, "Профиль", right_x, TOP - 43, right_w)
    profile = [
        "Data Scientist / ML-инженер с фокусом на классическое машинное обучение, табличные данные, корректную валидацию моделей и интерпретацию качества.",
        "Моя сильная сторона — глубокое понимание ML-алгоритмов не только на уровне fit-predict, но и на уровне внутренней механики: функции потерь, регуляризация, деревья решений, ансамбли, cross-validation, leakage, выбор метрик, подбор порогов и анализ ошибок.",
        "Умею проходить полный цикл работы с ML-задачей: разобраться в данных, собрать признаки, построить baseline, выбрать схему валидации, обучить модели, сравнить качество, проверить устойчивость результата и объяснить ограничения решения.",
        "Наиболее сильный практический фокус: classic ML, tabular ML, model validation, classification, trees and ensembles, feature engineering, metrics, interpretability.",
    ]
    for text in profile:
        y = para(c, text, right_x, y, right_w, BODY, after=4.5)


def sidebar_box(c, x, y, width, height):
    c.setStrokeColor(LINE)
    c.setLineWidth(0.7)
    c.line(x + width + 2.5 * mm, y, x + width + 2.5 * mm, y - height)


def vertical_separator(c, x, top, bottom):
    c.setStrokeColor(LINE)
    c.setLineWidth(0.7)
    c.line(x + 2.5 * mm, top, x + 2.5 * mm, bottom)


def sidebar_stack_focus(c, x, y, width, height, focus_y):
    sy = y - 7
    sy = section(c, "Стек", x, sy, width)

    stack = [
        ("Core", ["Python · JupyterLab"]),
        ("Данные", ["pandas · NumPy · scipy · SQL", "SQLite · PostgreSQL"]),
        ("Machine Learning", ["scikit-learn · CatBoost · XGBoost", "LightGBM · Optuna · SHAP"]),
        ("Визуализация", ["matplotlib · seaborn · plotly"]),
        ("Инженерия", ["Git · Docker · Linux"]),
        ("Deep Learning", ["PyTorch"]),
        ("Математика", ["линейная алгебра · теория вероятностей", "математическая статистика"]),
    ]
    for title, lines in stack:
        if title == "Математика":
            sy = stack_item(c, title, lines, x, sy, width, after=6.0, title_size=9.6, value_size=8.55, line_gap=9.8)
        else:
            sy = stack_item(c, title, lines, x, sy, width)

    sy = section(c, "Фокус", x, focus_y, width)
    focus = [
        "классическое машинное обучение;",
        "табличный ML;",
        "валидация моделей;",
        "risk ML / скоринг / антифрод;",
        "ML-инжиниринг;",
        "внутренние ML-инструменты;",
        "NLP / LLM / RAG как направление роста.",
    ]
    for item in focus:
        sy = bullet(c, item, x, sy, width, BULLET_TIGHT, after=1.0)
    return sy


def mlfs_block(c, x, y, width):
    y = section(c, "Опыт", x, y, width)
    y = project_title(c, "Machine Learning From Scratch", x, y, 10.9)
    meta_top = y
    mlfs_link = "GitHub: github.com/RisingGhost/Machine-Learning-from-scratch"
    y = para(c, f"Portfolio Projects / School 21<br/>июль 2025 — настоящее время<br/>{mlfs_link}", x, y, width, META, after=5.0)
    c.linkURL("https://github.com/RisingGhost/Machine-Learning-from-scratch", (x, meta_top - 30.0, x + text_width(mlfs_link, "Arial-Bold", 8.25), meta_top - 21.0), relative=0, thickness=0)
    y = para(c, "Серия из 7 проектов по классическому машинному обучению: от линейных моделей и валидации до деревьев, ансамблей, снижения размерности и кластеризации.", x, y, width, BODY_TIGHT, after=4.5)
    bullets = [
        "Реализовал с нуля на Python/NumPy 10+ ML-компонентов: Linear Regression, Lasso, Ridge, ElasticNet, Decision Tree Classifier/Regressor, Random Forest, Extra Trees, GBDT, K-Means, DBSCAN, custom split/CV generators и метрики.",
        "Собрал табличные ML-пайплайны до 124k строк и 30+ признаков: preprocessing, feature engineering, train/validation/test split, cross-validation, feature selection, Optuna, SHAP.",
        "Сравнивал собственные реализации с scikit-learn, CatBoost, XGBoost, LightGBM.",
        "Работал с MAE, RMSE, R², ROC-AUC, Gini, Precision, Recall, F1, silhouette score.",
        "Оформил проект как воспроизводимое портфолио: README, notebooks, локальные modules/scripts, requirements.",
    ]
    for item in bullets:
        y = bullet(c, item, x, y, width, BULLET_TIGHT, after=1.9)

    y -= 16
    c.setFont("Arial-Bold", 8.8)
    c.setFillColor(INK)
    selected_y = y
    c.drawString(x, y, "Избранные результаты:")
    y = para(
        c,
        "MAE в регрессии недвижимости снижена до ~758 против baseline ~1,077–1,131; собственная Linear Regression дала test MAE ~600 против sklearn ~598, совпадение качества ~99,67%; в Carvana classification ROC-AUC достигал ~0.74 на dataset около 73k строк.",
        x,
        y - 9.5,
        width,
        BODY_TIGHT,
    )
    return selected_y, y


def page_one(c):
    page_one_header(c)
    body_top = H - 116 * mm
    left_x = MARGIN_X
    sidebar_top = body_top + 7
    selected_y, mlfs_end = mlfs_block(c, MAIN_X, body_top, MAIN_W)
    sidebar_end = sidebar_stack_focus(c, left_x, sidebar_top, LEFT_W, sidebar_top - BOTTOM, selected_y)
    vertical_separator(c, left_x + LEFT_W, sidebar_top, min(sidebar_end, mlfs_end))


def sidebar_background(c, x, y, width, height):
    sy = y - 10
    sy = section(c, "Бэкграунд", x, sy, width)
    sy = para(
        c,
        "Физико-математический бэкграунд<br/>и опыт преподавания физики помогают<br/>мне выделять ключевые зависимости<br/>и объяснять технические решения<br/>простым языком.",
        x,
        sy,
        width,
        BACKGROUND,
        after=16,
    )
    sy = para(
        c,
        "Образование: НИЯУ МИФИ, ИИКС,<br/>применение и эксплуатация<br/>автоматизированных систем<br/>специального назначения (2022).",
        x,
        sy,
        width,
        BACKGROUND,
        after=16,
    )
    sy = para(
        c,
        "Дополнительное образование: Школа<br/>программирования от Сбера (School 21),<br/>направление Data Science / Machine Learning<br/>(2025-2026).",
        x,
        sy,
        width,
        BACKGROUND,
    )
    return sy


def project_block(c, title, meta_text, summary, bullets, x, y, width):
    y = project_title(c, title, x, y, 10.8)
    meta_top = y
    y = para(c, meta_text, x, y, width, META, after=5.2)
    if "github.com/RisingGhost/FinTrack" in meta_text:
        fintrack_link = "GitHub: github.com/RisingGhost/FinTrack"
        c.linkURL("https://github.com/RisingGhost/FinTrack", (x, meta_top - 20.7, x + text_width(fintrack_link, "Arial-Bold", 8.25), meta_top - 11.7), relative=0, thickness=0)
    y = para(c, summary, x, y, width, BODY_TIGHT, after=4.2)
    for item in bullets:
        y = bullet(c, item, x, y, width, BULLET_TIGHT, after=1.8)
    return y - 18


def page_two_main(c, x, y, width):
    y = section(c, "Опыт", x, y, width)
    y = project_block(
        c,
        "Analytics and Intro ML Pipeline",
        "Portfolio Projects / School 21<br/>май 2025 — июнь 2025",
        "End-to-end DS-пайплайн из 25+ ноутбуков и 35+ скриптов: ETL, preprocessing, feature engineering, SQL-аналитика, EDA, визуализации и базовое ML-моделирование.",
        [
            "Работал с Python, pandas, NumPy, SQL: очистка данных, объединение таблиц, агрегации, расчёт признаков и проверка гипотез.",
            "Строил визуальный анализ через matplotlib, seaborn, plotly: распределения, корреляции, временные ряды, категориальные срезы и сравнение групп.",
            "Подготовил базовые ML-эксперименты на scikit-learn: train/test split, preprocessing, baseline-модели и первичная оценка качества.",
        ],
        x,
        y,
        width,
    )

    y -= 4

    y = project_block(
        c,
        "Finance Tracker",
        "Личный инженерный проект<br/>GitHub: github.com/RisingGhost/FinTrack",
        "Telegram-бот для учёта личных финансов, сделанный как production-like backend-проект.",
        [
            "Асинхронный backend на Python, aiogram 3, asyncpg, PostgreSQL.",
            "UX на inline-кнопках: доходы, расходы, bills, бюджеты, месячные отчёты.",
            "Docker/VPS-развёртывание, бэкапы, восстановление и перенос проекта на новый сервер.",
        ],
        x,
        y,
        width,
    )
    y = para(c, "Проект показывает инженерную базу: умение доводить Python-код до работающего сервиса, а не ограничиваться ноутбуками.", x, y + 1, width, BODY_TIGHT, after=20)

    y = section(c, "Ожидания", x, y, width)
    y = para(c, "Ищу проактивную команду, где есть интерес к продукту, данным и качеству решений. Мне важно работать в среде, где можно задавать вопросы, предлагать идеи, проверять гипотезы и разбираться в задачах реально глубоко.", x, y, width, BODY_TIGHT, after=5)
    y = para(c, "Интересные направления:", x, y, width, BODY_TIGHT, after=2)
    focus = [
        "классическое машинное обучение;",
        "табличный ML;",
        "валидация моделей;",
        "risk ML / скоринг / антифрод;",
        "ML-инжиниринг;",
        "внутренние ML-инструменты;",
        "NLP / LLM / RAG как направление роста.",
    ]
    for item in focus:
        y = bullet(c, item, x, y, width, BULLET_TIGHT, after=1.0)
    y = para(c, "Хочу расти в ML/DS через реальные задачи и сильных людей рядом.", x, y - 1, width, BODY_TIGHT)
    return y


def page_two(c):
    top = H - 19 * mm
    sidebar_end = sidebar_background(c, MARGIN_X, top, LEFT_W, top - BOTTOM)
    main_end = page_two_main(c, MAIN_X, top - 10, MAIN_W)
    vertical_separator(c, MARGIN_X + LEFT_W, top, min(sidebar_end, main_end))


def build():
    register_fonts()
    prepare_photo()
    c = canvas.Canvas(str(OUT), pagesize=A4)
    c.setTitle("Борисков Даниил — ML Resume")

    page_base(c)
    page_one(c)
    c.showPage()

    page_base(c)
    page_two(c)
    c.save()


if __name__ == "__main__":
    build()
