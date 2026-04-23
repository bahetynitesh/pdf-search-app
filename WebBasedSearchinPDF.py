import os
import fitz  # PyMuPDF
import streamlit as st

UPLOAD_FOLDER = "pdf_store"
HIGHLIGHT_FOLDER = "highlighted_output"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(HIGHLIGHT_FOLDER, exist_ok=True)

st.title("📄 Multi-PDF Search Tool")

# Upload PDFs
uploaded_files = st.file_uploader(
    "Upload PDF files",
    type=["pdf"],
    accept_multiple_files=True
)

if uploaded_files:
    for uploaded_file in uploaded_files:
        file_path = os.path.join(UPLOAD_FOLDER, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.read())
    st.success("PDF(s) uploaded successfully!")

# Keyword input
keyword = st.text_input("Enter keyword to search")

# Search button
if st.button("Search in All PDFs"):
    if not keyword:
        st.warning("Please enter a keyword")
    else:
        results = []
        found_any = False

        for file in os.listdir(UPLOAD_FOLDER):
            if file.lower().endswith(".pdf"):
                pdf_path = os.path.join(UPLOAD_FOLDER, file)
                doc = fitz.open(pdf_path)

                for page_num in range(len(doc)):
                    page = doc[page_num]
                    matches = page.search_for(keyword)

                    if matches:
                        found_any = True
                        results.append(f"{file} | Page {page_num + 1} | Matches: {len(matches)}")

                doc.close()

        if found_any:
            st.subheader("Results:")
            for r in results:
                st.write(r)
        else:
            st.info("No matches found.")

# Highlight button
if st.button("Highlight & Save PDFs"):
    if not keyword:
        st.warning("Enter a keyword first")
    else:
        for file in os.listdir(UPLOAD_FOLDER):
            if file.lower().endswith(".pdf"):
                input_path = os.path.join(UPLOAD_FOLDER, file)
                output_path = os.path.join(HIGHLIGHT_FOLDER, f"highlighted_{file}")

                doc = fitz.open(input_path)

                for page in doc:
                    matches = page.search_for(keyword)
                    for m in matches:
                        page.add_highlight_annot(m)

                doc.save(output_path)
                doc.close()

        st.success("Highlighted PDFs saved!")

# Download section
st.subheader("Download Highlighted PDFs")
for file in os.listdir(HIGHLIGHT_FOLDER):
    file_path = os.path.join(HIGHLIGHT_FOLDER, file)
    with open(file_path, "rb") as f:
        st.download_button(
            label=f"Download {file}",
            data=f,
            file_name=file,
            mime="application/pdf"
        )
