#!/usr/bin/env python3
"""Test script to verify text chunking and document processing works correctly."""

import sys
sys.path.insert(0, '/d/Flutter Project/UniConnectAi/backend')

from app.utils.text import split_into_chunks, sanitize_text


def test_chunking():
    """Test different text formats to ensure chunking works."""
    
    # Test 1: FAQ format text
    faq_text = """
    Q: What is the admission deadline?
    A: The admission deadline for Fall 2024 is August 31st, 2024.
    
    Q: What are the semester fees?
    A: Semester fees are $5,000 for full-time students.
    
    Q: How do I apply?
    A: You can apply online at our website.
    """
    
    print("=" * 60)
    print("TEST 1: FAQ Format Text")
    print("=" * 60)
    print(f"Input length: {len(faq_text)} characters")
    
    sanitized = sanitize_text(faq_text)
    print(f"After sanitization: {len(sanitized)} characters")
    print(f"Sanitized text: {sanitized[:100]}...")
    
    chunks = split_into_chunks(sanitized)
    print(f"Number of chunks: {len(chunks)}")
    if chunks:
        for i, chunk in enumerate(chunks):
            print(f"  Chunk {i}: {len(chunk)} chars - {chunk[:50]}...")
    else:
        print("  ERROR: No chunks produced!")
    
    # Test 2: Plain text with sentences
    plain_text = """
    This is the first sentence. This is the second sentence. This is the third sentence.
    This is a paragraph with multiple sentences. Each sentence is important. We need to preserve context.
    """
    
    print("\n" + "=" * 60)
    print("TEST 2: Plain Text with Sentences")
    print("=" * 60)
    print(f"Input length: {len(plain_text)} characters")
    
    chunks = split_into_chunks(plain_text)
    print(f"Number of chunks: {len(chunks)}")
    if chunks:
        for i, chunk in enumerate(chunks):
            print(f"  Chunk {i}: {len(chunk)} chars - {chunk[:50]}...")
    else:
        print("  ERROR: No chunks produced!")
    
    # Test 3: Very short text
    short_text = "Hello world"
    
    print("\n" + "=" * 60)
    print("TEST 3: Very Short Text")
    print("=" * 60)
    print(f"Input: {short_text}")
    
    chunks = split_into_chunks(short_text)
    print(f"Number of chunks: {len(chunks)}")
    if chunks:
        for i, chunk in enumerate(chunks):
            print(f"  Chunk {i}: {chunk}")
    else:
        print("  ERROR: No chunks produced!")
    
    # Test 4: Text without periods
    no_period_text = "This is text without punctuation\nThis is another line\nAnd another"
    
    print("\n" + "=" * 60)
    print("TEST 4: Text Without Periods")
    print("=" * 60)
    print(f"Input length: {len(no_period_text)} characters")
    
    chunks = split_into_chunks(no_period_text)
    print(f"Number of chunks: {len(chunks)}")
    if chunks:
        for i, chunk in enumerate(chunks):
            print(f"  Chunk {i}: {len(chunk)} chars - {chunk[:50]}...")
    else:
        print("  ERROR: No chunks produced!")
    
    # Test 5: Empty text
    empty_text = ""
    
    print("\n" + "=" * 60)
    print("TEST 5: Empty Text")
    print("=" * 60)
    print(f"Input: '{empty_text}'")
    
    chunks = split_into_chunks(empty_text)
    print(f"Number of chunks: {len(chunks)}")
    print(f"Expected: 0 chunks - Got: {len(chunks)} chunks ✓" if len(chunks) == 0 else f"ERROR: Should be 0")
    
    # Test 6: Whitespace only
    whitespace_text = "   \n\n   \t  "
    
    print("\n" + "=" * 60)
    print("TEST 6: Whitespace Only")
    print("=" * 60)
    print(f"Input: '{repr(whitespace_text)}'")
    
    chunks = split_into_chunks(whitespace_text)
    print(f"Number of chunks: {len(chunks)}")
    print(f"Expected: 0 chunks - Got: {len(chunks)} chunks ✓" if len(chunks) == 0 else f"ERROR: Should be 0")
    
    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    test_chunking()
