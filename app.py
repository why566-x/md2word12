import os
import random
import shutil
import subprocess
import tempfile

import streamlit as st
import sympy as sp

x = sp.symbols("x")


def make_radical_quadratic_jhs(allow_a_not_one=True):
    """
    產生國中範圍內「帶有根式解」的一元二次方程式：
    直接由標準型 ax^2 + bx + c = 0 建構，確保判別式 delta = b^2 - 4ac > 0 且非完全平方數，
    並以國中常見的公式解形式呈現（不出現 i，也不出現超出國中的複雜分母根式）。
    """
    a = random.choice([1, 2, 3]) if allow_a_not_one else 1

    # 挑選國中常見、容易化簡的根號內數字（判別式 delta）
    # 讓 sqrt(delta) 可以化簡為 m * sqrt(rad)，其中 rad 屬於 {2, 3, 5, 6, 7}
    rad = random.choice([2, 3, 5, 6, 7])
    mult = random.choice([1, 2])
    delta = (mult**2) * rad
    sqrt_delta_tex = sp.latex(sp.sqrt(delta))

    if a == 1:
        # 令 (x - h)^2 = k，其中 k = mult^2 * rad（國中配方法最常見）
        h = random.randint(-6, 6)
        expr = sp.expand((x - h) ** 2 - delta)
        eq_latex = f"{sp.latex(expr)} = 0"
        if h == 0:
            ans_latex = f"x = \\pm {sqrt_delta_tex}"
        else:
            ans_latex = f"x = {h} \\pm {sqrt_delta_tex}"
        return eq_latex, ans_latex

    else:
        # a 為 2 或 3 時，挑 b 讓 delta = b^2 - 4ac > 0 且不為完全平方數
        # 改由根的形式 x = (u ± m*sqrt(rad)) / (2a) 反推，先決定 b 與 c
        # 這裡固定 b 為偶數或整數，讓分子可約分或維持國中公式解形式
        b = random.choice([-6, -4, -2, 0, 2, 4, 6])
        # 希望 b^2 - 4ac = delta  =>  4ac = b^2 - delta
        rem = b**2 - delta
        four_a = 4 * a
        # 調整 b 直到 (b^2 - delta) 能被 4a 整除，確保 c 為整數
        for candidate_b in range(-8, 9):
            if (candidate_b**2 - delta) % four_a == 0:
                b = candidate_b
                c = (b**2 - delta) // four_a
                break
        else:
            # 保底回退到 a = 1 的配方法題型
            h = random.randint(-5, 5)
            expr = sp.expand((x - h) ** 2 - delta)
            eq_latex = f"{sp.latex(expr)} = 0"
            ans_latex = (
                f"x = \\pm {sqrt_delta_tex}" if h == 0 else f"x = {h} \\pm {sqrt_delta_tex}"
            )
            return eq_latex, ans_latex

        expr = sp.expand(a * x**2 + b * x + c)
        eq_latex = f"{sp.latex(expr)} = 0"

        # 化簡公式解 x = (-b ± sqrt(delta)) / (2a)
        neg_b = -b
        two_a = 2 * a
        # 檢查 neg_b、mult 與 two_a 是否可同時約分
        g = sp.gcd(sp.gcd(abs(neg_b), mult), two_a)
        num_b = neg_b // g
        num_mult = mult // g
        den = two_a // g

        rad_part = sp.latex(sp.sqrt((num_mult**2) * rad))
        if den == 1:
            if num_b == 0:
                ans_latex = f"x = \\pm {rad_part}"
            else:
                ans_latex = f"x = {num_b} \\pm {rad_part}"
        else:
            if num_b == 0:
                ans_latex = f"x = \\pm \\frac{{{rad_part}}}{{{den}}}"
            else:
                ans_latex = f"x = \\frac{{{num_b} \\pm {rad_part}}}{{{den}}}"

        return eq_latex, ans_latex


def generate_mixed_questions(n, allow_leading_coeff_not_one=True):
    """產生國中範圍混合題型：相異根、重根、根式解、無實數解（絕不出現虛數 i）。"""
    items = []
    leading_choices = [2, 3, 4, -2, -3] if allow_leading_coeff_not_one else [1]

    for _ in range(n):
        q_type = random.choice(["distinct_root", "double_root", "radical", "no_real_root"])
        a = random.choice(leading_choices)

        if q_type == "distinct_root":
            # 1. 兩個相異實根（整數或國中常見最簡分數）
            if a != 1 and random.random() < 0.6:
                p = random.choice([2, 3, -2, -3])
                q = random.choice([1, 2])
                u = random.randint(-5, 5)
                v = random.randint(-5, 5)
                while sp.Rational(u, p) == sp.Rational(v, q):
                    v = random.randint(-5, 5)

                expr = sp.expand((p * x - u) * (q * x - v))
                eq_latex = f"{sp.latex(expr)} = 0"
                r1 = sp.Rational(u, p)
                r2 = sp.Rational(v, q)
                small, large = sorted([r1, r2])
                ans_latex = f"x = {sp.latex(small)} \\text{{ 或 }} x = {sp.latex(large)}"
            else:
                r1, r2 = random.sample(range(-8, 9), 2)
                expr = sp.expand(a * (x - r1) * (x - r2))
                eq_latex = f"{sp.latex(expr)} = 0"
                small, large = sorted([r1, r2])
                ans_latex = f"x = {small} \\text{{ 或 }} x = {large}"

        elif q_type == "double_root":
            # 2. 重根（完全平方式）
            if a != 1 and random.random() < 0.5:
                p = random.choice([2, 3, -2, -3])
                u = random.randint(-5, 5)
                while u == 0:
                    u = random.randint(-5, 5)
                expr = sp.expand((p * x - u) ** 2)
                eq_latex = f"{sp.latex(expr)} = 0"
                root_tex = sp.latex(sp.Rational(u, p))
                ans_latex = f"x = {root_tex} \\text{{（重根）}}"
            else:
                r = random.randint(-8, 8)
                expr = sp.expand(a * (x - r) ** 2)
                eq_latex = f"{sp.latex(expr)} = 0"
                ans_latex = f"x = {r} \\text{{（重根）}}"

        elif q_type == "radical":
            # 3. 帶有根式（國中範圍實數根式解，無虛數 i）
            eq_latex, ans_latex = make_radical_quadratic_jhs(
                allow_a_not_one=allow_leading_coeff_not_one
            )

        else:
            # 4. 無實數解：確保判別式 b^2 - 4ac < 0
            h = random.randint(-5, 5)
            m = random.randint(1, 8)
            if a > 0:
                expr = sp.expand(a * (x - h) ** 2 + m)
            else:
                expr = sp.expand(a * (x - h) ** 2 - m)
            eq_latex = f"{sp.latex(expr)} = 0"
            ans_latex = "\\text{無實數解（無解）}"

        items.append((eq_latex, ans_latex))
    return items


def generate_basic_questions(n, allow_leading_coeff_not_one=True):
    """產生國中基本整數／最簡分數根題目。"""
    items = []
    leading_choices = [2, 3, 4, -2, -3] if allow_leading_coeff_not_one else [1]

    for _ in range(n):
        a = random.choice(leading_choices)
        if a != 1 and random.random() < 0.6:
            p = random.choice([2, 3, -2, -3])
            q = random.choice([1, 2])
            u = random.randint(-5, 5)
            v = random.randint(-5, 5)
            expr = sp.expand((p * x - u) * (q * x - v))
            eq_latex = f"{sp.latex(expr)} = 0"

            r1 = sp.Rational(u, p)
            r2 = sp.Rational(v, q)
            if r1 == r2:
                ans_latex = f"x = {sp.latex(r1)} \\text{{（重根）}}"
            else:
                small, large = sorted([r1, r2])
                ans_latex = f"x = {sp.latex(small)} \\text{{ 或 }} x = {sp.latex(large)}"
        else:
            r1, r2 = random.randint(-9, 9), random.randint(-9, 9)
            expr = sp.expand(a * (x - r1) * (x - r2))
            eq_latex = f"{sp.latex(expr)} = 0"
            if r1 == r2:
                ans_latex = f"x = {r1} \\text{{（重根）}}"
            else:
                small, large = sorted([r1, r2])
                ans_latex = f"x = {small} \\text{{ 或 }} x = {large}"

        items.append((eq_latex, ans_latex))
    return items


def build_markdown(items, title="一元二次方程式練習"):
    q = "\n".join(f"{i}. 解一元二次方程式：${eq}$" for i, (eq, _) in enumerate(items, 1))
    a = "\n".join(f"{i}. ${ans}$" for i, (_, ans) in enumerate(items, 1))
    return f"# {title}\n\n{q}\n\n# 參考答案\n\n{a}\n"


def markdown_to_docx(md_text):
    """寫入暫存檔 → 呼叫 Pandoc → 讀回 docx 位元組。"""
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "exam.md")
        out = os.path.join(tmp, "exam.docx")
        with open(src, "w", encoding="utf-8") as f:
            f.write(md_text)
        subprocess.run(["pandoc", src, "-o", out], check=True)
        with open(out, "rb") as f:
            return f.read()


st.set_page_config(page_title="解一元二次方程式出題機 & Markdown 轉 Word", layout="wide")
st.title("解一元二次方程式出題機 & Markdown 轉 Word 工具")

if shutil.which("pandoc") is None:
    st.error("伺服器找不到 Pandoc，請確認 packages.txt 已設定。")
    st.stop()

# 使用分頁切換「自動出題」與「自訂 Markdown 轉 Word」
tab1, tab2 = st.tabs(["📝 解一元二次方程式自動出題", "🔄 自訂 Markdown 轉 Word"])

# --- 分頁 1：解一元二次方程式出題機 ---
with tab1:
    col_opt1, col_opt2 = st.columns([2, 1])
    with col_opt1:
        n = st.slider("題數", 5, 50, 10)
    with col_opt2:
        allow_a_not_one = st.checkbox("包含二次項係數不為 1（a ≠ 1）", value=True)

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("一元二次方程式混合題型", type="primary"):
            st.session_state.md = build_markdown(
                generate_mixed_questions(n, allow_leading_coeff_not_one=allow_a_not_one),
                title="一元二次方程式混合題型練習",
            )
    with col_btn2:
        if st.button("產生基本整數／有理數根題目"):
            st.session_state.md = build_markdown(
                generate_basic_questions(n, allow_leading_coeff_not_one=allow_a_not_one),
                title="解一元二次方程式練習",
            )

    if "md" in st.session_state:
        md = st.session_state.md
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Markdown 原始碼")
            st.code(md, language="markdown")
        with col2:
            st.subheader("預覽")
            st.markdown(md)

        st.download_button(
            "⬇️ 下載 Word 試卷（公式可編輯）",
            data=markdown_to_docx(md),
            file_name="quadratic_equations_exam.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

# --- 分頁 2：自訂 Markdown 轉 Word 功能 ---
with tab2:
    st.caption("支援貼上純文字或上傳 `.md` 檔，內含的 LaTeX 數學公式（`$x^2$`）會自動轉為 Word 原生可編輯公式。")

    uploaded_file = st.file_uploader("選擇或拖曳 Markdown 檔案（選填）", type=["md", "txt"])

    default_sample = "# 隨堂測驗\n\n1. 計算 $\\frac{1}{2} + \\frac{1}{3}$ 的值。\n2. 解一元二次方程式 $2x^2 - 5x + 2 = 0$。"
    if uploaded_file is not None:
        initial_text = uploaded_file.read().decode("utf-8")
    else:
        initial_text = st.session_state.get("custom_md_input", default_sample)

    custom_md = st.text_area(
        "在此輸入或編輯 Markdown 內容：",
        value=initial_text,
        height=260,
        key="custom_md_input",
    )

    col_left, col_right = st.columns(2)
    with col_left:
        st.subheader("即時預覽")
        if custom_md.strip():
            st.markdown(custom_md)
        else:
            st.info("請在上方輸入內容以查看預覽。")

    with col_right:
        st.subheader("匯出設定")
        file_name = st.text_input("輸出檔名（不需加 .docx）", value="custom_document")

        if st.button("轉換並準備下載 Word", type="primary", disabled=not custom_md.strip()):
            try:
                docx_bytes = markdown_to_docx(custom_md)
                st.session_state.converted_docx = docx_bytes
                st.session_state.converted_name = f"{file_name.strip() or 'document'}.docx"
                st.success("✅ 轉換成功！請點擊下方按鈕下載。")
            except subprocess.CalledProcessError as e:
                st.error(f"Pandoc 轉換失敗，請檢查語法是否正確：{e}")

        if "converted_docx" in st.session_state:
            st.download_button(
                label="⬇️ 下載轉換後的 Word 檔（.docx）",
                data=st.session_state.converted_docx,
                file_name=st.session_state.converted_name,
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )