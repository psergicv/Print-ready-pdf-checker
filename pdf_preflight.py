#!/usr/bin/env python3
"""
PDF Preflight Checker
A tool to analyze PDF files for print-readiness
"""

import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox
from pypdf import PdfReader
import pdfplumber
from datetime import datetime
from pathlib import Path


class PDFPreflightChecker:
    """Main class for PDF preflight checking"""
    
    def __init__(self):
        self.dpi_threshold = 300  # Configurable DPI threshold
        self.report_lines = []
        
    def analyze_pdf(self, pdf_path):
        """Main analysis function"""
        self.report_lines = []
        
        try:
            # Add header
            self._add_header(pdf_path)
            
            # Perform all checks
            self._check_general_info(pdf_path)
            self._check_page_sizes(pdf_path)
            self._check_bleed(pdf_path)
            self._check_color_mode(pdf_path)
            self._check_image_resolution(pdf_path)
            self._check_fonts(pdf_path)
            
            # Generate report
            return self._generate_report(pdf_path)
            
        except Exception as e:
            return self._generate_error_report(pdf_path, str(e))
    
    def _add_header(self, pdf_path):
        """Add report header"""
        self.report_lines.append("=" * 70)
        self.report_lines.append("PDF PREFLIGHT CHECK REPORT")
        self.report_lines.append("=" * 70)
        self.report_lines.append(f"File: {os.path.basename(pdf_path)}")
        self.report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.report_lines.append("=" * 70)
        self.report_lines.append("")
    
    def _check_general_info(self, pdf_path):
        """Check general PDF information"""
        self.report_lines.append("1. GENERAL INFORMATION")
        self.report_lines.append("-" * 70)
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                num_pages = len(pdf.pages)
                self.report_lines.append(f"Total pages: {num_pages}")
                
                # Get file size
                file_size = os.path.getsize(pdf_path)
                size_mb = file_size / (1024 * 1024)
                self.report_lines.append(f"File size: {size_mb:.2f} MB")
                
        except Exception as e:
            self.report_lines.append(f"Error reading general info: {str(e)}")
        
        self.report_lines.append("")
    
    def _check_page_sizes(self, pdf_path):
        """Check page sizes and consistency"""
        self.report_lines.append("2. PAGE SIZE")
        self.report_lines.append("-" * 70)
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                page_sizes = []
                
                for i, page in enumerate(pdf.pages):
                    # Get page dimensions in points
                    width_pt = page.width
                    height_pt = page.height
                    
                    # Convert points to millimeters (1 point = 0.352778 mm)
                    width_mm = width_pt * 0.352778
                    height_mm = height_pt * 0.352778
                    
                    page_sizes.append((width_mm, height_mm))
                    self.report_lines.append(f"Page {i+1}: {width_mm:.1f} x {height_mm:.1f} mm")
                
                # Check consistency
                if len(set(page_sizes)) == 1:
                    self.report_lines.append("\nSummary: ✓ All pages have the same size.")
                else:
                    self.report_lines.append("\nSummary: ⚠ WARNING: Not all pages have the same size!")
                    unique_sizes = set(page_sizes)
                    self.report_lines.append(f"   Found {len(unique_sizes)} different page sizes.")
                    
        except Exception as e:
            self.report_lines.append(f"Error checking page sizes: {str(e)}")
        
        self.report_lines.append("")
    
    def _check_bleed(self, pdf_path):
        """Check for bleed presence"""
        self.report_lines.append("3. BLEED")
        self.report_lines.append("-" * 70)
        
        try:
            reader = PdfReader(pdf_path)
            bleed_present = []
            
            for i, page in enumerate(reader.pages):
                # Get MediaBox (full page including bleed) and TrimBox/CropBox (trim area)
                media_box = page.mediabox if hasattr(page, 'mediabox') else page.get('/MediaBox')
                trim_box = page.trimbox if hasattr(page, 'trimbox') else page.get('/TrimBox')
                crop_box = page.cropbox if hasattr(page, 'cropbox') else page.get('/CropBox')
                
                # If TrimBox or CropBox is smaller than MediaBox, bleed is present
                has_bleed = False
                
                if trim_box and media_box:
                    # Compare boxes
                    if (float(media_box[0]) < float(trim_box[0]) or 
                        float(media_box[1]) < float(trim_box[1]) or
                        float(media_box[2]) > float(trim_box[2]) or 
                        float(media_box[3]) > float(trim_box[3])):
                        has_bleed = True
                elif crop_box and media_box and crop_box != media_box:
                    if (float(media_box[0]) < float(crop_box[0]) or 
                        float(media_box[1]) < float(crop_box[1]) or
                        float(media_box[2]) > float(crop_box[2]) or 
                        float(media_box[3]) > float(crop_box[3])):
                        has_bleed = True
                
                bleed_present.append(has_bleed)
            
            # Summary
            if all(bleed_present):
                self.report_lines.append("Status: ✓ Bleed appears to be present on all pages.")
            elif any(bleed_present):
                self.report_lines.append("Status: ⚠ Bleed appears to be present on some pages only.")
                pages_with_bleed = [i+1 for i, has_bleed in enumerate(bleed_present) if has_bleed]
                pages_without_bleed = [i+1 for i, has_bleed in enumerate(bleed_present) if not has_bleed]
                if pages_without_bleed:
                    self.report_lines.append(f"   Pages without bleed: {', '.join(map(str, pages_without_bleed))}")
            else:
                self.report_lines.append("Status: ⚠ WARNING: Bleed appears to be missing on all pages.")
                
        except Exception as e:
            self.report_lines.append(f"Unable to determine bleed status: {str(e)}")
            self.report_lines.append("Note: Bleed detection requires specific PDF box definitions.")
        
        self.report_lines.append("")
    
    def _check_color_mode(self, pdf_path):
        """Check color mode of images"""
        self.report_lines.append("4. COLOR MODE")
        self.report_lines.append("-" * 70)
        
        try:
            reader = PdfReader(pdf_path)
            rgb_pages = []
            cmyk_count = 0
            rgb_count = 0
            total_images = 0
            
            for page_num, page in enumerate(reader.pages):
                if '/Resources' in page and '/XObject' in page['/Resources']:
                    xobjects = page['/Resources']['/XObject'].get_object()
                    
                    for obj_name in xobjects:
                        obj = xobjects[obj_name]
                        
                        if obj.get('/Subtype') == '/Image':
                            total_images += 1
                            color_space = obj.get('/ColorSpace')
                            
                            # Check color space
                            if color_space:
                                if isinstance(color_space, str):
                                    if 'RGB' in color_space or color_space == '/DeviceRGB':
                                        rgb_count += 1
                                        if page_num + 1 not in rgb_pages:
                                            rgb_pages.append(page_num + 1)
                                    elif 'CMYK' in color_space or color_space == '/DeviceCMYK':
                                        cmyk_count += 1
                                elif isinstance(color_space, list) and len(color_space) > 0:
                                    cs_name = str(color_space[0])
                                    if 'RGB' in cs_name or cs_name == '/DeviceRGB':
                                        rgb_count += 1
                                        if page_num + 1 not in rgb_pages:
                                            rgb_pages.append(page_num + 1)
                                    elif 'CMYK' in cs_name or cs_name == '/DeviceCMYK':
                                        cmyk_count += 1
            
            # Summary
            if total_images == 0:
                self.report_lines.append("Status: No images detected in PDF.")
            elif rgb_count == 0:
                self.report_lines.append(f"Status: ✓ CMYK only ({cmyk_count} images checked).")
                self.report_lines.append("   No RGB images detected.")
            else:
                self.report_lines.append(f"Status: ⚠ WARNING: RGB images detected!")
                self.report_lines.append(f"   RGB images: {rgb_count}")
                self.report_lines.append(f"   CMYK images: {cmyk_count}")
                self.report_lines.append(f"   Pages with RGB images: {', '.join(map(str, rgb_pages))}")
                
        except Exception as e:
            self.report_lines.append(f"Error checking color mode: {str(e)}")
        
        self.report_lines.append("")
    
    def _check_image_resolution(self, pdf_path):
        """Check image resolution"""
        self.report_lines.append("5. IMAGE RESOLUTION")
        self.report_lines.append("-" * 70)
        
        try:
            reader = PdfReader(pdf_path)
            low_res_pages = []
            low_res_count = 0
            checked_images = 0
            
            for page_num, page in enumerate(reader.pages):
                if '/Resources' in page and '/XObject' in page['/Resources']:
                    xobjects = page['/Resources']['/XObject'].get_object()
                    
                    for obj_name in xobjects:
                        obj = xobjects[obj_name]
                        
                        if obj.get('/Subtype') == '/Image':
                            checked_images += 1
                            width = obj.get('/Width')
                            height = obj.get('/Height')
                            
                            if width and height:
                                # Try to get the actual size on the page
                                # This is a simplified approach
                                # For more accuracy, would need to parse the transformation matrix
                                
                                # Estimate DPI (simplified)
                                # Assuming typical A4 page at 72 DPI base
                                page_width = float(page.mediabox.width) if hasattr(page, 'mediabox') else 595
                                
                                # Rough DPI estimate: image pixels / (page width in inches)
                                estimated_dpi = (int(width) / (float(page_width) / 72))
                                
                                if estimated_dpi < self.dpi_threshold:
                                    low_res_count += 1
                                    if page_num + 1 not in low_res_pages:
                                        low_res_pages.append(page_num + 1)
            
            # Summary
            if checked_images == 0:
                self.report_lines.append("Status: No images detected in PDF.")
            elif low_res_count == 0:
                self.report_lines.append(f"Status: ✓ All images appear to be {self.dpi_threshold} DPI or higher.")
                self.report_lines.append(f"   ({checked_images} images checked)")
            else:
                self.report_lines.append(f"Status: ⚠ WARNING: Low-resolution images detected!")
                self.report_lines.append(f"   Images below {self.dpi_threshold} DPI: {low_res_count}")
                self.report_lines.append(f"   Pages with low-resolution images: {', '.join(map(str, low_res_pages))}")
                
            self.report_lines.append("\nNote: Resolution detection is estimated. Manual verification recommended.")
                
        except Exception as e:
            self.report_lines.append(f"Error checking image resolution: {str(e)}")
        
        self.report_lines.append("")
    
    def _check_fonts(self, pdf_path):
        """Check font embedding"""
        self.report_lines.append("6. FONTS")
        self.report_lines.append("-" * 70)
        
        try:
            reader = PdfReader(pdf_path)
            all_fonts = set()
            non_embedded_fonts = set()
            
            for page in reader.pages:
                if '/Resources' in page and '/Font' in page['/Resources']:
                    fonts = page['/Resources']['/Font'].get_object()
                    
                    for font_name in fonts:
                        font_obj = fonts[font_name].get_object()
                        
                        # Get font name
                        if '/BaseFont' in font_obj:
                            base_font = str(font_obj['/BaseFont'])
                            # Clean up font name
                            base_font = base_font.replace('/', '')
                            all_fonts.add(base_font)
                            
                            # Check if font is embedded
                            # Font is embedded if it has FontDescriptor with FontFile/FontFile2/FontFile3
                            is_embedded = False
                            if '/FontDescriptor' in font_obj:
                                font_desc = font_obj['/FontDescriptor']
                                if isinstance(font_desc, dict) or hasattr(font_desc, 'get_object'):
                                    if hasattr(font_desc, 'get_object'):
                                        font_desc = font_desc.get_object()
                                    
                                    if ('/FontFile' in font_desc or 
                                        '/FontFile2' in font_desc or 
                                        '/FontFile3' in font_desc):
                                        is_embedded = True
                            
                            if not is_embedded:
                                non_embedded_fonts.add(base_font)
            
            # Summary
            if len(all_fonts) == 0:
                self.report_lines.append("Status: No fonts detected.")
            else:
                self.report_lines.append(f"Fonts detected: {len(all_fonts)}")
                for font in sorted(all_fonts):
                    self.report_lines.append(f"   - {font}")
                
                self.report_lines.append("")
                
                if len(non_embedded_fonts) == 0:
                    self.report_lines.append("Status: ✓ All fonts appear to be embedded.")
                else:
                    self.report_lines.append("Status: ⚠ WARNING: Some fonts may not be embedded!")
                    self.report_lines.append("Fonts that may not be embedded:")
                    for font in sorted(non_embedded_fonts):
                        self.report_lines.append(f"   - {font}")
                        
        except Exception as e:
            self.report_lines.append(f"Error checking fonts: {str(e)}")
        
        self.report_lines.append("")
    
    def _generate_report(self, pdf_path):
        """Generate the final report file"""
        # Add footer
        self.report_lines.append("=" * 70)
        self.report_lines.append("END OF REPORT")
        self.report_lines.append("=" * 70)
        
        # Create report content
        report_content = "\n".join(self.report_lines)
        
        # Save report
        pdf_dir = os.path.dirname(pdf_path)
        pdf_name = Path(pdf_path).stem
        report_path = os.path.join(pdf_dir, f"{pdf_name}_report.txt")
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        return report_path
    
    def _generate_error_report(self, pdf_path, error_msg):
        """Generate an error report when analysis fails"""
        report_lines = []
        report_lines.append("=" * 70)
        report_lines.append("PDF PREFLIGHT CHECK REPORT - ERROR")
        report_lines.append("=" * 70)
        report_lines.append(f"File: {os.path.basename(pdf_path)}")
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("=" * 70)
        report_lines.append("")
        report_lines.append("ERROR: Analysis failed")
        report_lines.append("")
        report_lines.append(f"Reason: {error_msg}")
        report_lines.append("")
        report_lines.append("This may occur if:")
        report_lines.append("  - The file is not a valid PDF")
        report_lines.append("  - The PDF is corrupted")
        report_lines.append("  - The PDF is password-protected")
        report_lines.append("  - The PDF uses unsupported features")
        report_lines.append("")
        report_lines.append("=" * 70)
        
        # Save error report
        pdf_dir = os.path.dirname(pdf_path)
        pdf_name = Path(pdf_path).stem
        report_path = os.path.join(pdf_dir, f"{pdf_name}_report.txt")
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(report_lines))
        
        return report_path


def select_and_analyze_pdf():
    """Main function to select and analyze a PDF file"""
    # Create root window (hidden)
    root = tk.Tk()
    root.withdraw()
    
    # Show file selection dialog
    pdf_path = filedialog.askopenfilename(
        title="Select a PDF file to analyze",
        filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
    )
    
    if not pdf_path:
        messagebox.showinfo("Cancelled", "No file selected. Exiting.")
        return
    
    # Validate that it's a PDF
    if not pdf_path.lower().endswith('.pdf'):
        messagebox.showerror(
            "Invalid File",
            "The selected file is not a valid PDF.\n\n"
            "Please select a PDF file."
        )
        return
    
    # Check if file exists
    if not os.path.exists(pdf_path):
        messagebox.showerror("Error", "The selected file does not exist.")
        return
    
    # Analyze the PDF
    try:
        checker = PDFPreflightChecker()
        report_path = checker.analyze_pdf(pdf_path)
        
        # Show success message
        messagebox.showinfo(
            "Analysis Complete",
            f"PDF analysis complete!\n\n"
            f"Report saved to:\n{os.path.basename(report_path)}\n\n"
            f"Location: {os.path.dirname(report_path)}"
        )
        
        # Open the report in the default text editor
        if sys.platform == 'win32':
            os.startfile(report_path)
        elif sys.platform == 'darwin':
            os.system(f'open "{report_path}"')
        else:
            os.system(f'xdg-open "{report_path}"')
            
    except Exception as e:
        messagebox.showerror(
            "Error",
            f"An error occurred during analysis:\n\n{str(e)}"
        )


if __name__ == "__main__":
    select_and_analyze_pdf()