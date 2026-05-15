# Troubleshooting Document Upload Issues

## Error 1: "Document produced no content after processing"

### What This Means
Your document was uploaded, but the text extraction or chunking algorithm couldn't produce any readable chunks from it.

### Common Causes & Solutions

#### Cause 1: File is Corrupted or Empty
**Check**: Upload a simple text file first
```
Create a file: test.txt
Content:
This is a test document.
It has multiple lines.
Each line has content.
```

**Fix**:
- Try uploading this simple test.txt file
- If it works, your original file might be corrupted
- Download the file again and retry

---

#### Cause 2: PDF/DOCX Extraction Issues
**Check**: What file type are you using?

**For PDF files**:
- Make sure PDF is text-based (not scanned image)
- Try converting to text first
- Some PDFs need special handling

**Fix**:
```bash
# Try extracting text manually to test
python -c "
from pypdf import PdfReader
reader = PdfReader('your_file.pdf')
text = ''.join(page.extract_text() or '' for page in reader.pages)
print(f'Extracted: {len(text)} characters')
print('First 200 chars:', text[:200])
"
```

**For DOCX files**:
- Make sure the document has actual text content
- Some DOCX files only have empty paragraphs

**Fix**:
```bash
python -c "
from docx import Document
doc = Document('your_file.docx')
text = '\n'.join(p.text for p in doc.paragraphs)
print(f'Extracted: {len(text)} characters')
print('First 200 chars:', text[:200])
"
```

**For TXT files**:
- Ensure the file is actually UTF-8 or ASCII encoded
- Some TXT files might have special encoding

---

#### Cause 3: Text is Too Short or Mostly Whitespace
**Check**: After extraction, is there actual content?

**Fix**: Upload a longer document with more substantial content
- Minimum recommended: 200+ characters
- Better: 1000+ characters for good results

---

#### Cause 4: Very Recent Code Changes
After the latest RAG fixes, the text chunking algorithm changed.

**Check**: Restart your backend
```bash
# Kill the backend if running
# Then restart it
cd backend
python -m uvicorn app.main:app --reload
```

**Watch the backend console output** when uploading - you should see:
```
[INFO] Starting upload for file: sample.pdf
[INFO] File type validated: .pdf
[INFO] File read successfully: 2345 bytes
[INFO] File persisted to: /path/to/file.pdf
[INFO] Text extracted: 1234 characters
[INFO] Text split into 2 chunks
```

If you see "Text extracted: 0 characters", the extraction failed.

---

### Quick Fix (Nuclear Option)

If nothing works:

1. **Reset everything:**
   ```bash
   # Stop backend
   # Delete database
   rm backend/app.db
   
   # Delete uploads
   rm -rf backend/uploads/*
   
   # Delete vector store  
   rm -rf backend/chroma_db/*
   
   # Restart backend
   cd backend
   python -m uvicorn app.main:app --reload
   ```

2. **Create a simple test document:**
   ```
   File: simple_test.txt
   Content:
   University FAQ
   
   Question: What is the admission deadline?
   Answer: August 31st.
   
   Question: What is the tuition?
   Answer: $5000 per semester.
   ```

3. **Upload this simple file** - should work

4. **Ask a question about it** - should get answer

---

## Error 2: Internal Server Error on List Documents

### What This Means
The backend crashed when trying to list documents. Usually caused by database schema mismatch.

### Root Cause
The `status` field was added to the Document model, but your existing database doesn't have this column.

### Solution

#### Option A: Auto-Migration (Recommended)
The backend now automatically adds the `status` column on startup.

**Steps**:
1. Make sure you have the latest code
2. Restart backend:
   ```bash
   cd backend
   python -m uvicorn app.main:app --reload
   ```
3. Watch the output for:
   ```
   [INFO] Adding 'status' column to documents table...
   [INFO] Successfully added 'status' column
   ```
4. Try listing documents again

#### Option B: Manual Migration (If Auto-Migration Fails)

**For SQLite**:
```bash
python -c "
import sqlite3
conn = sqlite3.connect('backend/app.db')
cursor = conn.cursor()

# Check if column exists
cursor.execute(\"SELECT COUNT(*) FROM pragma_table_info('documents') WHERE name='status'\")
exists = cursor.fetchone()[0] > 0

if not exists:
    print('Adding status column...')
    cursor.execute(\"ALTER TABLE documents ADD COLUMN status VARCHAR(50) DEFAULT 'processing' NOT NULL\")
    conn.commit()
    print('Success!')
else:
    print('status column already exists')

conn.close()
"
```

**For PostgreSQL**:
```bash
# Connect to your database and run:
ALTER TABLE documents ADD COLUMN status VARCHAR(50) DEFAULT 'processing' NOT NULL;
```

#### Option C: Nuclear Reset (Safest if Multiple Issues)
```bash
# Stop backend completely
# Remove database
rm backend/app.db

# Backend will auto-create new database on startup with correct schema
python -m uvicorn app.main:app --reload
```

**Note**: This deletes all existing documents and chat history!

---

### Verifying the Fix

After migration, verify with:
```bash
# Check the column exists
python -c "
import sqlite3
conn = sqlite3.connect('backend/app.db')
cursor = conn.cursor()
cursor.execute('PRAGMA table_info(documents)')
columns = cursor.fetchall()
for col in columns:
    print(f'{col[1]}: {col[2]}')
conn.close()
"
```

Expected output should include:
```
id: INTEGER
filename: VARCHAR(255)
file_type: VARCHAR(50)
storage_path: VARCHAR(500)
source_type: VARCHAR(50)
status: VARCHAR(50)    ← Should see this
uploaded_by: INTEGER
created_at: DATETIME
```

---

## Verification Checklist

After applying fixes, verify:

- [ ] Backend starts without errors
- [ ] Can upload a simple TXT file
- [ ] Response shows `status: "completed"`
- [ ] Can list documents without crashing
- [ ] Can ask questions about uploaded document
- [ ] Get answers from document content

---

## Still Having Issues?

### Check the Backend Logs

When uploading, you should see detailed logs:
```
[INFO] Starting upload for file: sample.pdf
[INFO] File type validated: .pdf
[INFO] File read successfully: 2345 bytes
[INFO] Text extracted: 1234 characters
[INFO] Text split into 2 chunks
[INFO] Created document record 1 with 2 chunks
[INFO] Saved 2 chunks to database for document 1
[INFO] Generating embeddings for 2 chunks...
[INFO] Generated 2 embeddings
[INFO] Added 2 chunks to vector store
[INFO] Document 1 status updated to: completed
[INFO] Document upload complete. ID: 1, Status: completed
```

### Look for Errors Like:

**"No readable text found"** - File extraction returned empty text
**"Could not split into chunks"** - Chunking algorithm failed

---

## Testing Your Fix

Use the provided test script:
```bash
cd backend
python test_chunking.py
```

This will test the chunking algorithm with various inputs and show you:
- How many chunks are produced
- Size of each chunk
- First few characters of each chunk

---

## Next Steps

1. **Fix the immediate issue** using one of the solutions above
2. **Test with simple file** (test.txt with clear content)
3. **Verify upload works** (check for status: "completed")
4. **Test Q&A** (ask questions about uploaded content)
5. **Try complex files** (PDF, DOCX) once simple case works

---

## Support

If still stuck:
1. Check backend console output for specific error messages
2. Use `test_chunking.py` to verify text processing works
3. Try database reset if repeated issues
4. Review [RAG_TESTING_GUIDE.md](RAG_TESTING_GUIDE.md) for complete testing steps
