import os
import random
import shutil
import subprocess
import tempfile

import streamlit as st
import sympy as sp

x = sp.symbols("x")


def format_radical_solution(h, k):
    """將 x = h ± sqrt(k) 整理成簡潔的 LaTeX 答案字串。"""
    rad_tex = sp.latex(sp.sqrt(k))
    if h == 0:
        return f"x = \\pm {rad_tex}"
    return f"x = {h} \\pm {rad_tex}"


def generate_mixed_questions(n):
    """產生混合題型：相異整數根、重根、根式解、無實數解。"""
    items = []
    for _ in range(n):
        q_type = random.choice(["distinct_int", "double_root", "radical", "no_real_root"])

        if q_type == "distinct_int":
            # 1. 兩個相異整數根（可用十字交乘法或因式分解）
            r1, r2 = random.sample(range(-9, 10), 2)
            expr = sp.expand((x - r1) * (x - r2))
            eq_latex = f"{sp.latex(expr)} = 0"
            small, large = sorted([r1, r2])
            ans_latex = f"x = {small} \\text{{ 或 }} x = {large}"

        elif q_type == "double_root":
            # 2. 重根（完全平方式）
            r = random.randint(-9, 9)
            expr = sp.expand((x - r) ** 2)
            eq_latex = f"{sp.latex(expr)} = 0"
            ans_latex = f"x = {r} \\text{{（重根）}}"

        elif q_type == "radical":
            # 3. 帶有根式：由 (x - h)^2 = k 展開，k 選非完全平方數的正整數（如 2, 3, 5, 6, 7, 8, 10, 12）
            h = random.randint(-6, 6)
            non_squares = [2, 3, 5, 6, 7, 8, 10, 12]
            k = random.choice(non_squares)
            expr = sp.expand((x - h) ** 2 - k)
            eq_latex = f"{sp.latex(expr)} = 0"
            ans_latex = format_radical_solution(h, k)

        else:
            # 4. 無實數解：由 (x - h)^2 + m = 0 (m > 0) 展開，判別式 b^2 - 4ac < 0
            h = random.randint(-6, 6)
            m = random.randint(1, 10)
            expr = sp.expand((x - h) ** 2 + m)
            eq_latex = f"{sp.latex(expr)} = 0"
            ans_latex = "\\text{無實數解（無解）}"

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
    n = st.slider("題數", 5, 50, 10)

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("一元二次方程式混合題型", type="primary"):
            st.session_state.md = build_markdown(
                generate_mixed_questions(n),
                title="一元二次方程式混合題型練習",
            )
    with col_btn2:
        if st.button("產生基本整數根題目"):
            basic_items = []
            for _ in range(n):
                r1, r2 = random.randint(-9, 9), random.randint(-9, 9)
                expr = sp.expand((x - r1) * (x - r2))
                eq_latex = f"{sp.latex(expr)} = 0"
                if r1 == r2:
                    ans_latex = f"x = {r1} \\text{{（重根）}}"
                else:
                    small, large = sorted([r1, r2])
                    ans_latex = f"x = {small} \\text{{ 或 }} x = {large}"
                basic_items.append((eq_latex, ans_latex))
            st.session_state.md = build_markdown(
                basic_items,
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

    default_sample = "# 隨堂測驗\n\n1. 計算 $\\frac{1}{2} + \\frac{1}{3}$ 的值。\n2. 解一元二次方程式 $x^2 - 5x + 6 = 0$。"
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