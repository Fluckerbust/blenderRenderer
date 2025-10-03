"""
Advanced Document Processor for Blender Documentation RAG System
Handles HTML, Markdown, and text parsing with semantic chunking
Preserves code blocks, section headers, and metadata
"""

import os
import re
import json
import hashlib
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from bs4 import BeautifulSoup
import tiktoken
from urllib.parse import urljoin, urlparse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class DocumentChunk:
    """Represents a semantic chunk of documentation"""
    id: str
    content: str
    metadata: Dict[str, Any]
    token_count: int
    source_file: str
    section: str
    chunk_index: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'content': self.content,
            'metadata': self.metadata,
            'token_count': self.token_count,
            'source_file': self.source_file,
            'section': self.section,
            'chunk_index': self.chunk_index
        }

class BlenderDocumentProcessor:
    """Processes Blender documentation files into semantic chunks"""
    
    def __init__(self, chunk_size: int = 768, overlap: int = 128):
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.tokenizer = tiktoken.get_encoding("cl100k_base")  # GPT-3.5/4 tokenizer
        
        # API function patterns for better metadata extraction
        self.api_patterns = {
            'function': re.compile(r'def\s+(\w+)\s*\(', re.MULTILINE),
            'class': re.compile(r'class\s+(\w+)', re.MULTILINE),
            'property': re.compile(r'@property\s+def\s+(\w+)', re.MULTILINE),
            'operator': re.compile(r'bpy\.ops\.(\w+)\.(\w+)', re.MULTILINE),
            'type': re.compile(r'bpy\.types\.(\w+)', re.MULTILINE),
            'data': re.compile(r'bpy\.data\.(\w+)', re.MULTILINE)
        }
        
        # Section hierarchy patterns
        self.section_patterns = [
            re.compile(r'<h([1-6])[^>]*>([^<]+)</h[1-6]>', re.IGNORECASE),
            re.compile(r'^#{1,6}\s+(.+)$', re.MULTILINE),
            re.compile(r'<title[^>]*>([^<]+)</title>', re.IGNORECASE)
        ]
        
        self.processed_chunks = []
        self.document_metadata = {}
    
    def process_documentation_folders(self, api_folder: str, manual_folder: str) -> List[DocumentChunk]:
        """Process both API and manual documentation folders"""
        
        logger.info("Starting documentation processing...")
        
        # Process API documentation
        api_chunks = self.process_folder(
            api_folder, 
            source_type="Python API", 
            version="4.5"
        )
        
        # Process user manual
        manual_chunks = self.process_folder(
            manual_folder, 
            source_type="User Manual", 
            version="4.5"
        )
        
        all_chunks = api_chunks + manual_chunks
        logger.info(f"Processed {len(all_chunks)} total chunks")
        
        return all_chunks
    
    def process_folder(self, folder_path: str, source_type: str, version: str) -> List[DocumentChunk]:
        """Process all files in a documentation folder"""
        
        folder_path = Path(folder_path)
        if not folder_path.exists():
            logger.error(f"Folder not found: {folder_path}")
            return []
        
        chunks = []
        
        # Process HTML files
        html_files = list(folder_path.rglob("*.html"))
        logger.info(f"Processing {len(html_files)} HTML files from {source_type}")
        
        for html_file in html_files:
            try:
                file_chunks = self.process_html_file(html_file, source_type, version)
                chunks.extend(file_chunks)
            except Exception as e:
                logger.error(f"Error processing {html_file}: {e}")
        
        # Process Markdown files
        md_files = list(folder_path.rglob("*.md"))
        logger.info(f"Processing {len(md_files)} Markdown files from {source_type}")
        
        for md_file in md_files:
            try:
                file_chunks = self.process_markdown_file(md_file, source_type, version)
                chunks.extend(file_chunks)
            except Exception as e:
                logger.error(f"Error processing {md_file}: {e}")
        
        logger.info(f"Generated {len(chunks)} chunks from {source_type}")
        return chunks
    
    def process_html_file(self, file_path: Path, source_type: str, version: str) -> List[DocumentChunk]:
        """Process HTML documentation file"""
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception as e:
            logger.error(f"Could not read {file_path}: {e}")
            return []
        
        # Parse HTML
        soup = BeautifulSoup(content, 'html.parser')
        
        # Remove navigation, scripts, and styling
        for tag in soup.find_all(['script', 'style', 'nav', 'footer', 'header']):
            tag.decompose()
        
        # Extract title and main content
        title = self.extract_title(soup)
        main_content = self.extract_main_content(soup)
        
        if not main_content.strip():
            return []
        
        # Extract metadata
        metadata = self.extract_html_metadata(soup, file_path, source_type, version, title)
        
        # Create chunks
        chunks = self.create_semantic_chunks(
            content=main_content,
            file_path=str(file_path),
            metadata=metadata
        )
        
        return chunks
    
    def process_markdown_file(self, file_path: Path, source_type: str, version: str) -> List[DocumentChunk]:
        """Process Markdown documentation file"""
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception as e:
            logger.error(f"Could not read {file_path}: {e}")
            return []
        
        # Extract title from first heading or filename
        title_match = re.search(r'^#{1,3}\s+(.+)$', content, re.MULTILINE)
        title = title_match.group(1) if title_match else file_path.stem
        
        # Extract metadata
        metadata = self.extract_markdown_metadata(content, file_path, source_type, version, title)
        
        # Create chunks
        chunks = self.create_semantic_chunks(
            content=content,
            file_path=str(file_path),
            metadata=metadata
        )
        
        return chunks
    
    def extract_title(self, soup: BeautifulSoup) -> str:
        """Extract title from HTML document"""
        
        # Try title tag first
        title_tag = soup.find('title')
        if title_tag and title_tag.get_text().strip():
            return title_tag.get_text().strip()
        
        # Try h1 tag
        h1_tag = soup.find('h1')
        if h1_tag and h1_tag.get_text().strip():
            return h1_tag.get_text().strip()
        
        # Try first heading
        for tag in soup.find_all(['h1', 'h2', 'h3']):
            if tag.get_text().strip():
                return tag.get_text().strip()
        
        return "Untitled"
    
    def extract_main_content(self, soup: BeautifulSoup) -> str:
        """Extract main content from HTML, preserving structure"""
        
        # Try to find main content area
        main_selectors = [
            'main', '.main', '#main',
            '.content', '#content', '.document',
            '.body', '.rst-content', '.section'
        ]
        
        main_content = None
        for selector in main_selectors:
            main_content = soup.select_one(selector)
            if main_content:
                break
        
        if not main_content:
            main_content = soup.find('body') or soup
        
        # Clean up content while preserving structure
        text_content = []
        
        for element in main_content.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'pre', 'code', 'li', 'div']):
            if element.name.startswith('h'):
                # Preserve heading hierarchy
                level = element.name[1]
                heading_text = element.get_text().strip()
                if heading_text:
                    text_content.append(f"\n{'#' * int(level)} {heading_text}\n")
            
            elif element.name == 'pre':
                # Preserve code blocks
                code_text = element.get_text()
                if code_text.strip():
                    text_content.append(f"\n```\n{code_text}\n```\n")
            
            elif element.name == 'code':
                # Preserve inline code
                code_text = element.get_text().strip()
                if code_text and len(code_text) > 3:  # Skip very short code spans
                    text_content.append(f"`{code_text}`")
            
            elif element.name in ['p', 'div', 'li']:
                # Regular text content
                text = element.get_text().strip()
                if text and len(text) > 10:  # Skip very short text
                    text_content.append(text)
        
        return ' '.join(text_content)
    
    def extract_html_metadata(self, soup: BeautifulSoup, file_path: Path, 
                             source_type: str, version: str, title: str) -> Dict[str, Any]:
        """Extract metadata from HTML document"""
        
        metadata = {
            'source': source_type,
            'version': version,
            'title': title,
            'file_path': str(file_path),
            'file_name': file_path.name,
            'tags': [],
            'functions': [],
            'classes': [],
            'operators': [],
            'section_type': 'unknown'
        }
        
        # Determine section type from file path and content
        file_stem = file_path.stem.lower()
        
        if 'bpy.ops.' in file_stem:
            metadata['section_type'] = 'operators'
            metadata['tags'].extend(['operators', 'api'])
        elif 'bpy.types.' in file_stem:
            metadata['section_type'] = 'types'
            metadata['tags'].extend(['types', 'api'])
        elif 'bpy.data.' in file_stem:
            metadata['section_type'] = 'data'
            metadata['tags'].extend(['data', 'api'])
        elif any(keyword in file_stem for keyword in ['bmesh', 'geometry', 'mesh']):
            metadata['section_type'] = 'geometry'
            metadata['tags'].extend(['geometry', 'modeling'])
        elif any(keyword in file_stem for keyword in ['material', 'shader', 'node']):
            metadata['section_type'] = 'materials'
            metadata['tags'].extend(['materials', 'shading'])
        elif any(keyword in file_stem for keyword in ['animation', 'anim', 'keyframe']):
            metadata['section_type'] = 'animation'
            metadata['tags'].extend(['animation'])
        elif any(keyword in file_stem for keyword in ['render', 'cycles', 'eevee']):
            metadata['section_type'] = 'rendering'
            metadata['tags'].extend(['rendering'])
        
        # Extract API elements from content
        content_text = soup.get_text()
        
        for pattern_name, pattern in self.api_patterns.items():
            matches = pattern.findall(content_text)
            if pattern_name == 'operator':
                # Operators have module.function format
                operators = [f"{match[0]}.{match[1]}" for match in matches]
                metadata['operators'].extend(operators[:10])  # Limit to prevent overflow
            elif pattern_name in ['function', 'class', 'property']:
                metadata[f'{pattern_name}s'] = matches[:10]  # Limit to prevent overflow
        
        # Add UI-related tags
        if any(keyword in content_text.lower() for keyword in ['interface', 'ui', 'panel', 'menu', 'button']):
            metadata['tags'].append('ui')
        
        if any(keyword in content_text.lower() for keyword in ['workflow', 'tutorial', 'guide']):
            metadata['tags'].append('tutorial')
        
        # Remove duplicates
        metadata['tags'] = list(set(metadata['tags']))
        
        return metadata
    
    def extract_markdown_metadata(self, content: str, file_path: Path, 
                                 source_type: str, version: str, title: str) -> Dict[str, Any]:
        """Extract metadata from Markdown document"""
        
        metadata = {
            'source': source_type,
            'version': version,
            'title': title,
            'file_path': str(file_path),
            'file_name': file_path.name,
            'tags': [],
            'functions': [],
            'classes': [],
            'operators': [],
            'section_type': 'documentation'
        }
        
        # Extract API elements from content
        for pattern_name, pattern in self.api_patterns.items():
            matches = pattern.findall(content)
            if pattern_name == 'operator':
                operators = [f"{match[0]}.{match[1]}" for match in matches]
                metadata['operators'].extend(operators[:10])
            elif pattern_name in ['function', 'class', 'property']:
                metadata[f'{pattern_name}s'] = matches[:10]
        
        # Add content-based tags
        content_lower = content.lower()
        if any(keyword in content_lower for keyword in ['geometry', 'node', 'procedural']):
            metadata['tags'].append('geometry_nodes')
        
        if any(keyword in content_lower for keyword in ['material', 'shader', 'texture']):
            metadata['tags'].append('materials')
        
        if any(keyword in content_lower for keyword in ['animation', 'keyframe', 'timeline']):
            metadata['tags'].append('animation')
        
        return metadata
    
    def create_semantic_chunks(self, content: str, file_path: str, metadata: Dict[str, Any]) -> List[DocumentChunk]:
        """Create semantic chunks from document content"""
        
        if not content.strip():
            return []
        
        # Tokenize content
        tokens = self.tokenizer.encode(content)
        
        if len(tokens) <= self.chunk_size:
            # Content fits in single chunk
            chunk_id = self.generate_chunk_id(content, file_path, 0)
            chunk = DocumentChunk(
                id=chunk_id,
                content=content,
                metadata=metadata.copy(),
                token_count=len(tokens),
                source_file=file_path,
                section=metadata.get('title', 'Unknown'),
                chunk_index=0
            )
            return [chunk]
        
        # Split into overlapping chunks
        chunks = []
        chunk_index = 0
        
        for start in range(0, len(tokens), self.chunk_size - self.overlap):
            end = min(start + self.chunk_size, len(tokens))
            chunk_tokens = tokens[start:end]
            
            # Decode back to text
            chunk_content = self.tokenizer.decode(chunk_tokens)
            
            # Try to end chunks at natural boundaries
            chunk_content = self.adjust_chunk_boundaries(chunk_content, start > 0, end < len(tokens))
            
            # Create chunk metadata
            chunk_metadata = metadata.copy()
            chunk_metadata['chunk_start_token'] = start
            chunk_metadata['chunk_end_token'] = end
            chunk_metadata['total_tokens'] = len(tokens)
            
            chunk_id = self.generate_chunk_id(chunk_content, file_path, chunk_index)
            
            chunk = DocumentChunk(
                id=chunk_id,
                content=chunk_content,
                metadata=chunk_metadata,
                token_count=len(chunk_tokens),
                source_file=file_path,
                section=metadata.get('title', 'Unknown'),
                chunk_index=chunk_index
            )
            
            chunks.append(chunk)
            chunk_index += 1
            
            if end >= len(tokens):
                break
        
        return chunks
    
    def adjust_chunk_boundaries(self, content: str, has_previous: bool, has_next: bool) -> str:
        """Adjust chunk boundaries to preserve semantic units"""
        
        lines = content.split('\n')
        
        # Try to end at natural boundaries
        boundary_patterns = [
            r'^\s*$',  # Empty line
            r'^\s*#+\s',  # Heading
            r'^\s*```',  # Code block boundary
            r'^\s*-+\s*$',  # Horizontal rule
            r'^\s*\*\s',  # List item
            r'^\s*\d+\.\s',  # Numbered list
        ]
        
        # If this is not the last chunk, try to end at a good boundary
        if has_next and lines:
            for i in range(len(lines) - 1, max(0, len(lines) - 20), -1):
                line = lines[i]
                if any(re.match(pattern, line) for pattern in boundary_patterns):
                    content = '\n'.join(lines[:i + 1])
                    break
        
        # If this is not the first chunk, try to start at a good boundary
        if has_previous and lines:
            for i in range(min(20, len(lines))):
                line = lines[i]
                if any(re.match(pattern, line) for pattern in boundary_patterns):
                    content = '\n'.join(lines[i:])
                    break
        
        return content.strip()
    
    def generate_chunk_id(self, content: str, file_path: str, chunk_index: int) -> str:
        """Generate unique ID for chunk"""
        
        # Create hash from content and metadata
        content_hash = hashlib.md5(content.encode('utf-8')).hexdigest()[:8]
        file_hash = hashlib.md5(file_path.encode('utf-8')).hexdigest()[:8]
        
        return f"{file_hash}_{chunk_index:03d}_{content_hash}"
    
    def save_processed_chunks(self, chunks: List[DocumentChunk], output_file: str):
        """Save processed chunks to JSON file"""
        
        chunk_data = [chunk.to_dict() for chunk in chunks]
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump({
                'chunks': chunk_data,
                'metadata': {
                    'total_chunks': len(chunks),
                    'chunk_size': self.chunk_size,
                    'overlap': self.overlap,
                    'processing_timestamp': __import__('time').time()
                }
            }, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved {len(chunks)} chunks to {output_file}")
    
    def load_processed_chunks(self, input_file: str) -> List[DocumentChunk]:
        """Load processed chunks from JSON file"""
        
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        chunks = []
        for chunk_data in data['chunks']:
            chunk = DocumentChunk(
                id=chunk_data['id'],
                content=chunk_data['content'],
                metadata=chunk_data['metadata'],
                token_count=chunk_data['token_count'],
                source_file=chunk_data['source_file'],
                section=chunk_data['section'],
                chunk_index=chunk_data['chunk_index']
            )
            chunks.append(chunk)
        
        logger.info(f"Loaded {len(chunks)} chunks from {input_file}")
        return chunks

def main():
    """Test the document processor"""
    
    processor = BlenderDocumentProcessor(chunk_size=768, overlap=128)
    
    # Define paths
    api_folder = "blender_python_reference_4_5"
    manual_folder = "blender_manual_v450_en.html"
    output_file = "processed_chunks.json"
    
    # Process documentation
    chunks = processor.process_documentation_folders(api_folder, manual_folder)
    
    # Save results
    processor.save_processed_chunks(chunks, output_file)
    
    # Print statistics
    print(f"\nProcessing complete!")
    print(f"Total chunks: {len(chunks)}")
    print(f"Average chunk size: {sum(c.token_count for c in chunks) / len(chunks):.1f} tokens")
    
    # Show sample chunks
    print(f"\nSample chunks:")
    for i, chunk in enumerate(chunks[:3]):
        print(f"\nChunk {i + 1}:")
        print(f"  ID: {chunk.id}")
        print(f"  Section: {chunk.section}")
        print(f"  Source: {chunk.metadata['source']}")
        print(f"  Tags: {chunk.metadata['tags']}")
        print(f"  Content preview: {chunk.content[:200]}...")

if __name__ == "__main__":
    main()
