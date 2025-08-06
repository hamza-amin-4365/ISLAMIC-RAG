"""English Quran text-aware chunking strategies."""

import re
from typing import List, Dict, Any
from loguru import logger

from ..core.config import ChunkingConfig


class IslamicChunker:
    """Chunker specialized for English Islamic texts (primarily Quran)."""

    def __init__(self, config: ChunkingConfig):
        self.config = config

        # Patterns for English Quran text structures
        self.verse_pattern = re.compile(
            r'(?:'
            r'^\s*\d+\.\s|'  # Simple number at start of line like "1. "
            r'\d+:\d+\s|'    # Standard format (2:255)
            r'verse\s+\d+\.'  # Explicit verse mention
            r')',
            re.MULTILINE
        )
        
        self.chapter_pattern = re.compile(
            r'(?:'
            r'^\s*\d+\.\s+[A-Z\s]+\s*\([a-z][a-z\-]+\)|'  # Format: "1. THE OPENING (al-Fatihah)"
            r'(?:SURAH|Surah|سورة)\s+[A-Za-z\-]+|'  # Various Surah mentions
            r'(?:Chapter|CHAPTER)\s+\d+'  # Chapter number format
            r')',
            re.MULTILINE | re.UNICODE
        )
        
        # Additional pattern for bismillah which often starts chapters
        self.bismillah_pattern = re.compile(
            r'In the name of Allah,?\s+(?:the Gracious,?\s+the Merciful|the Most Gracious,?\s+the Most Merciful)'
        )
    
    def chunk_text(self, text: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Chunk text using English Quran-aware strategies."""
        if metadata is None:
            metadata = {}

        text_type = metadata.get('type', 'general')
        logger.debug(f"Chunking text of type: {text_type}")
        logger.debug(f"First 200 chars of text: {text[:200]}")

        # Fall back to general chunking if no verses found in Quran text
        if text_type == 'quran':
            chunks = self._chunk_quran(text, metadata)
            if not chunks:
                logger.warning("No verses found in Quran text, falling back to general chunking")
                chunks = self._chunk_general(text, metadata)
            return chunks
        else:
            return self._chunk_general(text, metadata)
    
    def _chunk_quran(self, text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Chunk Quran text respecting verse boundaries."""
        chunks = []
        
        if not self.config.respect_verse_boundaries:
            logger.debug("Verse boundaries disabled, using general chunking")
            return self._chunk_general(text, metadata)

        # First try to find verses
        verses = self._split_by_verses(text)
        
        if not verses:
            logger.warning("No verses found in text, trying general chunking")
            return self._chunk_general(text, metadata)
            
        logger.info(f"Found {len(verses)} verses in text")
        
        # Create chunks with max 5 verses each or when size limit is reached
        MAX_VERSES_PER_CHUNK = 5
        current_chunk = ""
        current_verses = []
        current_chapter = None
        verse_count = 0
        
        for verse_num, verse_text in verses:
            # Check for chapter headers in verse text
            chapter_match = self.chapter_pattern.search(verse_text)
            if chapter_match:
                current_chapter = chapter_match.group()
                logger.debug(f"Found chapter: {current_chapter}")
            
            # Check if adding this verse would exceed chunk size
            potential_chunk = current_chunk + f"\n{verse_text}" if current_chunk else verse_text
            
            # Add metadata about verse location
            verse_metadata = {
                'verse_id': verse_num,
                'chapter': current_chapter,
                **metadata
            }
            
            # Create new chunk if we hit size limit or max verses per chunk
            if (len(potential_chunk.split()) > self.config.chunk_size and current_chunk) or \
               verse_count >= MAX_VERSES_PER_CHUNK:
                # Save current chunk
                chunks.append(self._create_chunk(
                    current_chunk.strip(),
                    {**metadata, 'verses': current_verses}
                ))
                
                # Start new chunk with current verse
                current_chunk = verse_text
                current_verses = [verse_metadata]
                verse_count = 1
            else:
                current_chunk = potential_chunk
                current_verses.append(verse_metadata)
                verse_count += 1
            
            logger.debug(f"Current chunk has {verse_count} verses, {len(current_chunk.split())} words")
        
        # Add final chunk
        if current_chunk and current_chunk.strip():
            chunks.append(self._create_chunk(
                current_chunk.strip(),
                {**metadata, 'verses': current_verses}
            ))
        
        logger.info(f"Generated {len(chunks)} chunks from Quran text")
        return chunks
    

    
    def _chunk_general(self, text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """General chunking strategy."""
        chunks = []
        words = text.split()
        
        for i in range(0, len(words), self.config.chunk_size - self.config.chunk_overlap):
            chunk_words = words[i:i + self.config.chunk_size]
            chunk_text = " ".join(chunk_words)
            chunks.append(self._create_chunk(chunk_text, metadata))
        
        return chunks
    
    def _split_by_verses(self, text: str) -> List[tuple]:
        """Split text by verse numbers."""
        verses = []
        current_chapter = None
        lines = text.split('\n')
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            
            # Check for chapter header
            chapter_match = self.chapter_pattern.match(line)
            if chapter_match:
                current_chapter = line.strip()
                logger.debug(f"Found chapter: {current_chapter}")
                continue
            
            # Check for verse number at start of line
            verse_match = self.verse_pattern.match(line)
            if verse_match:
                verse_num = verse_match.group().strip()
                # Get the rest of the line after the verse number
                verse_text = line[len(verse_match.group()):].strip()
                
                # If it's a multi-line verse, collect continuing lines
                while i + 1 < len(lines) and lines[i + 1].strip() and not self.verse_pattern.match(lines[i + 1]):
                    i += 1
                    verse_text += " " + lines[i].strip()
                
                if verse_text:
                    metadata = {
                        'verse_number': verse_num.rstrip('.').strip(),
                        'chapter': current_chapter
                    }
                    
                    # Special handling for Bismillah
                    if self.bismillah_pattern.match(verse_text):
                        metadata['is_bismillah'] = True
                    
                    verses.append((verse_num, verse_text))
                    logger.debug(f"Found verse {verse_num}: {verse_text[:50]}...")
        
        if not verses:
            logger.warning("No verses found with the current patterns")
            logger.debug(f"Text sample: {text[:200]}")
        else:
            logger.info(f"Successfully split text into {len(verses)} verses")
        
        return verses
    

    
    def _chunk_by_sentences(self, text: str) -> List[str]:
        """Chunk text by sentences for English text."""
        sentences = re.split(r'[.!?]', text)
        chunks = []
        current_chunk = ""

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            potential_chunk = current_chunk + " " + sentence if current_chunk else sentence

            if len(potential_chunk.split()) > self.config.chunk_size and current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = sentence
            else:
                current_chunk = potential_chunk

        if current_chunk.strip():
            chunks.append(current_chunk.strip())

        return chunks
    
    def _create_chunk(self, text: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Create a chunk dictionary."""
        return {
            "content": text,
            "metadata": metadata,
            "word_count": len(text.split()),
            "char_count": len(text)
        }