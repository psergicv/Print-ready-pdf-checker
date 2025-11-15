# Print Ready PDF Checker

A Windows-compatible tool for automatically checking PDF files for print-readiness.

![Status](https://img.shields.io/badge/status-stable-green)
![Platform](https://img.shields.io/badge/platform-Windows-blue)
![Python](https://img.shields.io/badge/python-3.8+-blue)

## 🎯 Overview

Print Ready PDF Checker is an internal tool designed for design teams to automatically analyze PDF files and detect common print production issues before sending files to print.

## ✨ Features

- **Automatic Analysis** - One-click PDF checking
- **Print-Ready Validation** - Checks critical print specifications
- **Clear Reports** - Human-readable text reports with issue highlighting
- **No Command Line** - Simple GUI file selection
- **Fast** - Analyzes typical files in seconds

### Checks Performed

- ✅ **Page Size** - Detects dimensions (in mm) and consistency across pages
- ✅ **Bleed** - Verifies bleed presence for proper trimming
- ✅ **Color Mode** - Identifies RGB images (should be CMYK for print)
- ✅ **Image Resolution** - Flags low-resolution images (< 300 DPI)
- ✅ **Font Embedding** - Detects non-embedded fonts

## 🚀 Quick Start

### Prerequisites

- Windows 10 or Windows 11
- Python 3.8 or higher ([Download here](https://www.python.org/downloads/))
  - ⚠️ Make sure to check "Add Python to PATH" during installation

### Installation

1. **Download this repository**
   ```
   Click the green "Code" button above → Download ZIP
   Extract to a folder (e.g., C:\PDFPreflightChecker)
   ```

2. **Install dependencies** (one-time setup)
   ```
   Double-click INSTALL.bat
   Wait for "INSTALLATION COMPLETE!" message
   ```

3. **Run the tool**
   ```
   Double-click RUN_PDF_CHECKER.bat
   Select a PDF file
   Review the generated report
   ```

## 📖 Usage

### For Designers (Daily Use)

1. Double-click `RUN_PDF_CHECKER.bat`
2. Select the PDF file you want to check
3. Wait a few seconds for analysis
4. Review the report (opens automatically)
5. Look for ⚠️ warning symbols indicating issues

### Understanding Reports

Reports are saved as `[filename]_report.txt` in the same folder as the analyzed PDF.

**Symbols:**
- ✓ = Check passed (no issues)
- ⚠ = Warning (issue detected)

**Example Output:**
```
======================================================================
PRINT READY PDF CHECKER
======================================================================
File: Brochure.pdf
Generated: 2025-11-11 10:30:45
======================================================================

2. PAGE SIZE
----------------------------------------------------------------------
Page 1: 210.0 x 297.0 mm
Page 2: 210.0 x 297.0 mm
Summary: ✓ All pages have the same size.

4. COLOR MODE
----------------------------------------------------------------------
Status: ⚠ WARNING: RGB images detected!
   RGB images: 2
   Pages with RGB images: 1, 3
```

## 📚 Documentation

- **[USER_GUIDE.txt](USER_GUIDE.txt)** - Comprehensive user manual
- **[QUICK_START_CHECKLIST.txt](QUICK_START_CHECKLIST.txt)** - Step-by-step checklist
- **[INSTALLATION_NOTES.txt](INSTALLATION_NOTES.txt)** - Python setup help
- **[EXAMPLE_REPORT.txt](EXAMPLE_REPORT.txt)** - Sample report output
- **[ADVANCED_CONFIG.txt](ADVANCED_CONFIG.txt)** - Customization guide

## 🔧 Configuration

The DPI threshold can be adjusted in `pdf_preflight.py`:

```python
self.dpi_threshold = 300  # Change this value
```

For more customization options, see [ADVANCED_CONFIG.txt](ADVANCED_CONFIG.txt).

## 📋 Requirements

**Python packages** (installed automatically by INSTALL.bat):
- pypdf >= 5.0.0
- pdfplumber >= 0.11.0
- Pillow >= 10.0.0

## 🐛 Troubleshooting

### "Python is not recognized as a command"
- Reinstall Python and check "Add Python to PATH"

### "No module named 'tkinter'"
- Install Python from [python.org](https://www.python.org) (tkinter is included)

### GUI window doesn't appear
- Right-click `RUN_PDF_CHECKER.bat` → Run as administrator

See [USER_GUIDE.txt](USER_GUIDE.txt) for more troubleshooting help.

## 🗂️ Project Structure

```
pdf-preflight-checker/
├── pdf_preflight.py          # Main script
├── RUN_PDF_CHECKER.bat       # Windows launcher
├── INSTALL.bat               # Dependency installer
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── LICENSE                   # License information
├── .gitignore               # Git ignore rules
└── docs/
    ├── USER_GUIDE.txt
    ├── INSTALLATION_NOTES.txt
    ├── EXAMPLE_REPORT.txt
    ├── ADVANCED_CONFIG.txt
    ├── QUICK_START_CHECKLIST.txt
    └── DELIVERABLES_SUMMARY.txt
```

## 📝 Known Limitations

- Bleed detection requires properly defined PDF boxes (MediaBox, TrimBox)
- Image resolution is estimated - manual verification recommended for critical work
- Password-protected PDFs cannot be analyzed
- Requires Python installation

## 🚦 Roadmap

Future enhancements under consideration:
- [ ] External configuration file (config.ini)
- [ ] Batch processing of multiple PDFs
- [ ] PDF/X compliance checking
- [ ] Spot color detection
- [ ] HTML report format
- [ ] Executable version (no Python required)

## 🤝 Contributing

This is an internal tool, but suggestions and improvements are welcome:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

Created for internal use for design teams to streamline PDF preflight checking.

## 🙏 Acknowledgments

- Built with [pypdf](https://github.com/py-pdf/pypdf) and [pdfplumber](https://github.com/jsvine/pdfplumber)
- Inspired by professional preflight tools

## 📞 Support

For questions or issues:
1. Check the [USER_GUIDE.txt](USER_GUIDE.txt)
2. Review [Troubleshooting](#-troubleshooting) section above
3. Contact your IT department

---

**Version:** 1.0  
**Last Updated:** November 2025  
**Status:** Production Ready