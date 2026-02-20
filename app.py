import streamlit as st
import os
import tempfile
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.tools import BaseTool
from langchain_core.messages import HumanMessage
from langgraph.prebuilt import create_react_agent

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="TEKNOFEST Teknik Rapor AI (LangChain)", page_icon="🚀", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stButton>button { width: 100%; border-radius: 5px; height: 3em; background-color: #007bff; color: white; }
    </style>
    """, unsafe_allow_html=True)

st.title("🚀 TEKNOFEST & TÜBİTAK Teknik Rapor Hazırlayıcı")
st.info("Ajan Mimarisi: Dökümanı otonom analiz eden AI ajanları ile rapor oluşturma.")

# --- SIDEBAR: KONFİGÜRASYON ---
with st.sidebar:
    st.header("⚙️ Sistem Ayarları")
    model_name = st.text_input("LLM Modeli (Ollama)", value="gpt-oss:120b-cloud")
    embed_model = st.text_input("Embedding Modeli", value="nomic-embed-text")
    chunk_size = st.slider("Metin Parçalama Boyutu", 500, 2000, 1000)
    
    st.divider()
    st.markdown("### 📄 Referans Rapor (Opsiyonel)")
    reference_file = st.file_uploader("Örnek Rapor (PDF)", type="pdf", help="AI bu raporun tarzını taklit eder.")

    st.divider()
    with st.expander("📝 Prompt Ayarları (Gelişmiş)", expanded=False):
        default_analyst_prompt = """Sen Kıdemli bir Sistem Tasarım Mühendisisin. Savunma sanayii ve robotik projelerinde uzmansın.
Görevin: Verilen döküman parçasını inceleyip teknik inovasyonu, sistem mimarisini ve sayısal parametreleri (motor, yazılım, sensör vb.) bulup çıkarmaktır.
Sadece gerçek verilere odaklan, yorum katma.
Sorulan soruyu yanıtlamak için 'search_pdf' aracını kullan."""
        
        analyst_system_prompt = st.text_area("Analist Ajanı Promptu", value=default_analyst_prompt, height=150)

        default_writer_prompt = """Sen Teknik Dokümantasyon Uzmanısın. Akademik yazım kurallarına ve TEKNOFEST şartnamelerine hakimsin.
Görevin: Gelen teknik analiz verilerini resmi, pasif çatılı (yapılmıştır, seçilmiştir) ve profesyonel bir rapora dönüştürmektir.

Eğer bir REFERANS RAPOR İÇERİĞİ verilirse, oradaki dil, başlık yapısı ve üslubu taklit et."""
        writer_system_prompt = st.text_area("Yazar Ajanı Promptu", value=default_writer_prompt, height=150)

    st.divider()
    st.markdown("### 🤖 İş Akışı")
    st.write("1. 🕵️ Analist Ajanı (PDF'i tarar)")
    st.write("2. ✍️ Yazar Ajanı (Raporu yazar)")

# --- RAG FONKSİYONU ---
def process_pdf_to_retriever(uploaded_file):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        tmp_file.write(uploaded_file.getvalue())
        tmp_path = tmp_file.name

    loader = PyPDFLoader(tmp_path)
    docs = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=150)
    splits = text_splitter.split_documents(docs)
    
    embeddings = OllamaEmbeddings(model=embed_model)
    vectorstore = Chroma.from_documents(documents=splits, embedding=embeddings)
    
    os.remove(tmp_path)
    return vectorstore.as_retriever(search_kwargs={"k": 5})

# --- ANA EKRAN ---
uploaded_file = st.file_uploader("Teknik Tasarım Verileri (PDF)", type="pdf")

if uploaded_file:
    st.success(f"✅ '{uploaded_file.name}' analize hazır.")
    
    if st.button("Teknik Rapor Oluştur"):
        with st.status("🧠 Ajanlar çalışıyor...", expanded=True) as status:
            
            # 1. Hafıza ve Model Kurulumu
            st.write("📄 Veriler vektörleniyor...")
            retriever = process_pdf_to_retriever(uploaded_file)
            llm = ChatOllama(model=model_name, temperature=0)

            # Tool Tanımlama
            def search_pdf_func(query: str) -> str:
                """PDF dökümanı içinde teknik bilgi aramak için bu aracı kullan. Soruyu input olarak ver."""
                docs = retriever.invoke(query)
                return "\n\n".join([d.page_content for d in docs])

            from langchain_core.tools import tool

            @tool
            def search_pdf(query: str) -> str:
                """PDF dökümanı içinde teknik bilgi aramak için bu aracı kullan. Soruyu input olarak ver."""
                docs = retriever.invoke(query)
                return "\n\n".join([d.page_content for d in docs])

            tools = [search_pdf]

            # Referans Rapor İşleme
            reference_text = ""
            if reference_file:
                st.write("📘 Referans rapor okunuyor...")
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_ref:
                    tmp_ref.write(reference_file.getvalue())
                    tmp_ref_path = tmp_ref.name
                
                ref_loader = PyPDFLoader(tmp_ref_path)
                ref_docs = ref_loader.load()
                reference_text = "\n".join([d.page_content for d in ref_docs[:10]])
                os.remove(tmp_ref_path)
                st.write("✅ Referans stil alındı.")

            # --- 2. ANALİST AJANI (ANALYST AGENT) ---
            st.write("🕵️ Analist Ajanı dökümanı inceliyor...")
            
            agent_executor = create_react_agent(llm, tools, prompt=analyst_system_prompt)
            
            question_text = "Projenin Mekanik Tasarım, Yazılım Algoritması ve Özgünlük noktalarını detaylıca analiz et. Sayısal verileri kaçırma."
            
            response = agent_executor.invoke({"messages": [HumanMessage(content=question_text)]})
            
            # Son mesajı al (AI'ın final cevabı)
            analysis_result = response["messages"][-1].content
            
            st.text_area("Analiz Sonucu (Debug)", value=analysis_result, height=200)

            # --- 3. YAZICI ZİNCİRİ (WRITER CHAIN) ---
            st.write("✍️ Yazar Ajanı raporu derliyor...")
            
            writer_prompt_template = ChatPromptTemplate.from_messages([
                ("system", writer_system_prompt),
                ("user", """Aşağıdaki teknik analiz verilerini kullanarak bir rapor oluştur.
                
Başlıklar:
## 1. Sistem Tasarımı ve Mimarisi
## 2. Özgünlük ve Yenilikçi Yönler
## 3. Teknik Uygulanabilirlik

Referans Stil: {style_guide}

Teknik Veriler: {analysis_results}""")
            ])
            
            writer_chain = writer_prompt_template | llm | StrOutputParser()
            
            final_report = writer_chain.invoke({
                "analysis_results": analysis_result, 
                "style_guide": reference_text if reference_text else "Standart akademik dilde yaz."
            })
            
            status.update(label="✨ Rapor Hazır!", state="complete", expanded=False)

        # --- ÇIKTI ALANI ---
        st.divider()
        st.subheader("📝 Oluşturulan Teknik Rapor")
        st.markdown(final_report)
        
        # PDF oluşturma fonksiyonu
        def markdown_to_pdf(text: str) -> bytes:
            """Markdown metnini basit formatlı PDF'e dönüştürür."""
            import io
            import re
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.units import cm
            from reportlab.lib.enums import TA_JUSTIFY
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            
            # Türkçe karakter desteği için Arial fontunu kaydet
            fonts_dir = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts')
            try:
                pdfmetrics.registerFont(TTFont('Arial', os.path.join(fonts_dir, 'arial.ttf')))
                pdfmetrics.registerFont(TTFont('Arial-Bold', os.path.join(fonts_dir, 'arialbd.ttf')))
                pdfmetrics.registerFont(TTFont('Arial-Italic', os.path.join(fonts_dir, 'ariali.ttf')))
                font_name = 'Arial'
                font_bold = 'Arial-Bold'
                font_italic = 'Arial-Italic'
            except Exception:
                font_name = 'Helvetica'
                font_bold = 'Helvetica-Bold'
                font_italic = 'Helvetica-Oblique'
            
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4,
                                    leftMargin=2.5*cm, rightMargin=2.5*cm,
                                    topMargin=2.5*cm, bottomMargin=2.5*cm)
            
            styles = getSampleStyleSheet()
            
            # Özel stiller (Türkçe destekli font ile)
            styles.add(ParagraphStyle(
                name='TurkishBody',
                parent=styles['Normal'],
                fontName=font_name,
                fontSize=11,
                leading=16,
                alignment=TA_JUSTIFY,
                spaceAfter=8
            ))
            styles.add(ParagraphStyle(
                name='TurkishH1',
                parent=styles['Heading1'],
                fontName=font_bold,
                fontSize=16,
                leading=22,
                spaceAfter=12,
                spaceBefore=16
            ))
            styles.add(ParagraphStyle(
                name='TurkishH2',
                parent=styles['Heading2'],
                fontName=font_bold,
                fontSize=14,
                leading=18,
                spaceAfter=10,
                spaceBefore=12
            ))
            
            def md_to_html(line):
                """Markdown bold/italic'i ReportLab uyumlu HTML'e dönüştür."""
                # Önce **bold** → <b>bold</b>
                line = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', line)
                # Sonra *italic* → <i>italic</i>
                line = re.sub(r'\*(.+?)\*', r'<i>\1</i>', line)
                return line
            
            story = []
            
            for line in text.split('\n'):
                line = line.strip()
                if not line:
                    story.append(Spacer(1, 6))
                    continue
                
                # Markdown başlık tespiti
                if line.startswith('## '):
                    clean = line.lstrip('#').strip().replace('**', '')
                    story.append(Paragraph(clean, styles['TurkishH2']))
                elif line.startswith('# '):
                    clean = line.lstrip('#').strip().replace('**', '')
                    story.append(Paragraph(clean, styles['TurkishH1']))
                else:
                    clean = md_to_html(line)
                    story.append(Paragraph(clean, styles['TurkishBody']))
            
            doc.build(story)
            pdf_bytes = buffer.getvalue()
            buffer.close()
            return pdf_bytes
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.download_button(
                label="📄 Raporu Markdown Olarak İndir",
                data=str(final_report),
                file_name="teknofest_rapor.md",
                mime="text/markdown"
            )
        
        with col2:
            try:
                pdf_data = markdown_to_pdf(final_report)
                st.download_button(
                    label="📕 Raporu PDF Olarak İndir",
                    data=pdf_data,
                    file_name="teknofest_rapor.pdf",
                    mime="application/pdf"
                )
            except Exception as e:
                st.error(f"PDF oluşturulurken hata: {e}")