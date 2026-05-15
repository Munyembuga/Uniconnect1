import re
from html import unescape


def sanitize_text(value: str) -> str:
    cleaned = unescape(value)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.strip()


def split_into_chunks(text: str, chunk_size: int = 800, overlap: int = 120) -> list[str]:
    """Split text into overlapping chunks with sentence-aware boundaries."""
    if not text:
        return []

    text = sanitize_text(text)
    
    # If text is too short, return as single chunk
    if len(text) < 100:
        return [text] if text.strip() else []
    
    chunks: list[str] = []
    
    # Try to split by sentences first (. ! ?)
    # This regex splits on period/exclamation/question mark followed by space
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    # Filter out empty sentences
    sentences = [s.strip() for s in sentences if s.strip()]
    
    if not sentences:
        # If no sentences found, just split the text into chunks
        # This handles text without punctuation
        start = 0
        while start < len(text):
            end = min(len(text), start + chunk_size)
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            start = end
        return chunks if chunks else [text]
    
    # Build chunks from sentences
    current_chunk = ""
    for sentence in sentences:
        # Add sentence to current chunk if it fits
        test_chunk = (current_chunk + " " + sentence).strip() if current_chunk else sentence
        
        if len(test_chunk) <= chunk_size:
            current_chunk = test_chunk
        else:
            # Current chunk is full, save it and start new one
            if current_chunk:
                chunks.append(current_chunk)
            
            # If single sentence is too long, split it by words
            if len(sentence) > chunk_size:
                words = sentence.split()
                word_chunk = ""
                for word in words:
                    test_word_chunk = (word_chunk + " " + word).strip() if word_chunk else word
                    if len(test_word_chunk) <= chunk_size:
                        word_chunk = test_word_chunk
                    else:
                        if word_chunk:
                            chunks.append(word_chunk)
                        word_chunk = word
                current_chunk = word_chunk
            else:
                current_chunk = sentence
    
    # Add remaining chunk
    if current_chunk:
        chunks.append(current_chunk)
    
    # Ensure we have at least one chunk
    if not chunks:
        chunks = [text[:chunk_size]]
    
    # Add overlap between consecutive chunks
    if len(chunks) > 1 and overlap > 0:
        overlapped_chunks = [chunks[0]]
        for i in range(1, len(chunks)):
            prev_chunk = chunks[i-1]
            current = chunks[i]
            
            # Add last `overlap` characters from previous chunk to current
            if len(prev_chunk) >= overlap:
                overlap_text = prev_chunk[-overlap:]
                overlapped_chunks.append(overlap_text + " " + current)
            else:
                overlapped_chunks.append(current)
        
        return overlapped_chunks
    
    return chunks
