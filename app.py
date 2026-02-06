import streamlit as st
import os
import tempfile
import zipfile
import shutil
import time

# ---------- IMPORT auto_mask ----------
try:
    from auto_mask import mask_pdf, mask_docx
except Exception as e:
    st.error(f"❌ Failed to import auto_mask.py: {e}")
    st.stop()

# ---------- PAGE ----------
st.set_page_config(page_title="CV Auto Mask", layout="centered")
st.title("🔒 CV Auto Masking Tool")
st.write("Upload PDF/DOCX CVs or a ZIP. Masked files will be returned as a ZIP.")
st.divider()

uploaded_files = st.file_uploader(
    "Upload CV files or ZIP",
    type=["pdf", "docx", "zip"],
    accept_multiple_files=True
)

if st.button("🚀 Start Masking"):
    if not uploaded_files:
        st.warning("Please upload at least one file.")
        st.stop()

    temp_dir = tempfile.mkdtemp()  # ✅ Windows-safe temp dir
    masked_files = []

    try:
        with st.spinner("Masking CVs..."):

            for uploaded in uploaded_files:
                name = uploaded.name.lower()
                input_path = os.path.join(temp_dir, uploaded.name)

                with open(input_path, "wb") as f:
                    f.write(uploaded.read())

                if name.endswith(".zip"):
                    with zipfile.ZipFile(input_path, "r") as zip_ref:
                        zip_ref.extractall(temp_dir)

                    for root, _, files in os.walk(temp_dir):
                        for file in files:
                            if file.lower().endswith((".pdf", ".docx")):
                                src = os.path.join(root, file)
                                out = os.path.join(temp_dir, f"masked_{file}")

                                if file.lower().endswith(".pdf"):
                                    mask_pdf(src, out)
                                else:
                                    mask_docx(src, out)

                                masked_files.append(out)
                else:
                    out = os.path.join(temp_dir, f"masked_{uploaded.name}")

                    if name.endswith(".pdf"):
                        mask_pdf(input_path, out)
                    else:
                        mask_docx(input_path, out)

                    masked_files.append(out)

            zip_path = os.path.join(temp_dir, "masked_cvs.zip")
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
                for f in masked_files:
                    zipf.write(f, arcname=os.path.basename(f))

            with open(zip_path, "rb") as f:
                st.download_button(
                    "⬇ Download Masked CVs",
                    f,
                    file_name="masked_cvs.zip",
                    mime="application/zip"
                )

        st.success("✅ Masking completed successfully!")

    finally:
        # 🔒 CRITICAL: delay + safe cleanup for Windows
        time.sleep(1)
        try:
            shutil.rmtree(temp_dir)
        except Exception:
            pass  # ignore Windows file-lock issues
