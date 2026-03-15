import os
import uuid
from pathlib import Path
from typing import Iterator
from dataclasses import dataclass
import zipfile
import xml.etree.ElementTree as ET

from bs4 import BeautifulSoup


@dataclass
class Chapter:
    title: str
    content: str


@dataclass
class BookMetadata:
    title: str
    author: str


class EPUBParser:
    def __init__(self, epub_path: str):
        self.epub_path = epub_path
        self.temp_dir = None
    
    def extract_metadata(self) -> BookMetadata:
        with zipfile.ZipFile(self.epub_path, 'r') as zf:
            opf_files = [f for f in zf.namelist() if f.endswith('.opf')]
            
            if not opf_files:
                raise ValueError("No OPF file found in EPUB")
            
            opf_content = zf.read(opf_files[0])
            tree = ET.fromstring(opf_content)
            
            ns = {'opf': 'http://www.idpf.org/2007/opf', 'dc': 'http://purl.org/dc/elements/1.1/'}
            
            title = ""
            title_elem = tree.find('.//dc:title', ns)
            if title_elem is not None:
                title = title_elem.text or ""
            
            author = ""
            creator_elem = tree.find('.//dc:creator', ns)
            if creator_elem is not None:
                author = creator_elem.text or ""
            
            return BookMetadata(title=title, author=author)
    
    def extract_chapters(self) -> list[Chapter]:
        chapters = []
        
        with zipfile.ZipFile(self.epub_path, 'r') as zf:
            html_files = sorted([f for f in zf.namelist() 
                                if f.endswith('.html') or f.endswith('.xhtml')])
            
            for html_file in html_files:
                try:
                    content = zf.read(html_file)
                    soup = BeautifulSoup(content, 'lxml')
                    
                    title = soup.find('title')
                    title = title.text if title else os.path.basename(html_file)
                    
                    for tag in soup(['script', 'style', 'nav']):
                        tag.decompose()
                    
                    text = soup.get_text(separator='\n', strip=True)
                    
                    if len(text) > 100:
                        chapters.append(Chapter(title=title, content=text))
                except Exception:
                    continue
        
        return chapters
    
    def cleanup(self):
        pass
