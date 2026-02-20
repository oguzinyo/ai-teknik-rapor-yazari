# 🚀 TEKNOFEST & TÜBİTAK Teknik Rapor Hazırlayıcı

AI destekli, PDF dokümanlarını analiz ederek profesyonel teknik raporlar oluşturan bir Streamlit uygulaması.

## 📋 Özellikler

- **Ajan Mimarisi** — İki aşamalı otonom iş akışı:
  1. 🕵️ **Analist Ajanı**: Yüklenen PDF'i RAG (Retrieval-Augmented Generation) ile tarar ve teknik içeriği analiz eder
  2. ✍️ **Yazar Ajanı**: Analiz sonuçlarını resmi ve profesyonel bir teknik rapora dönüştürür
- **Referans Rapor Desteği** — Örnek bir rapor yükleyerek üslup ve format taklidi yapılabilir
- **Çoklu Çıktı Formatı** — Oluşturulan rapor Markdown veya PDF olarak indirilebilir
- **Türkçe Karakter Desteği** — PDF çıktısında tam Türkçe karakter uyumluluğu
- **Özelleştirilebilir Promptlar** — Analist ve Yazar ajanlarının sistem promptları arayüzden düzenlenebilir

## 🛠️ Teknoloji Yığını

| Kategori | Teknoloji |
|---|---|
| **Arayüz** | Streamlit |
| **LLM** | Ollama (yerel model) |
| **RAG Framework** | LangChain + LangGraph |
| **Vektör Veritabanı** | ChromaDB |
| **Embedding** | Nomic Embed Text (Ollama) |
| **PDF İşleme** | PyPDF, ReportLab |

## ⚙️ Kurulum

### Gereksinimler

- Python 3.10+
- [Ollama](https://ollama.com/) yüklü ve çalışır durumda

### Adımlar

1. **Depoyu klonlayın:**
   ```bash
   git clone <repo-url>
   cd teknik-rapor-ai
   ```

2. **Bağımlılıkları yükleyin:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Ollama modellerini indirin:**
   ```bash
   ollama pull nomic-embed-text
   ollama pull <tercih-ettiginiz-model>
   ```

## 🚀 Kullanım

1. **Uygulamayı başlatın:**
   ```bash
   streamlit run app.py
   ```

2. **Sol panelden ayarları yapın:**
   - LLM modeli ve embedding modeli seçin
   - Analist ve Yazar ajanlarının promptlarını özelleştirin

3. **PDF yükleyin ve rapor oluşturun:**
   - Teknik tasarım verilerinizi içeren PDF'i yükleyin
   - Opsiyonel olarak bir referans rapor ekleyin
   - "Teknik Rapor Oluştur" butonuna tıklayın

4. **Raporu indirin:**
   - Markdown (`.md`) veya PDF (`.pdf`) formatında indirebilirsiniz

## 📁 Proje Yapısı

```
teknik-rapor-ai/
├── app.py              # Ana Streamlit uygulaması (Ajan iş akışı + RAG)
├── makePdf.py          # PDF oluşturma yardımcı modülü
├── requirements.txt    # Python bağımlılıkları
└── README.md           # Bu dosya
```

## 📄 Lisans

Bu proje eğitim amaçlı geliştirilmiştir.
