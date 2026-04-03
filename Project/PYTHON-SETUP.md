# Python/Streamlit Setup Guide

## 🚀 Quick Start

### 1. Install Python Dependencies

```bash
# Install all required packages
pip install -r requirements.txt

# Or install manually
pip install streamlit requests markdown python-dotenv
```

### 2. Get Groq API Key

1. Visit [console.groq.com](https://console.groq.com)
2. Sign up for free account
3. Go to API Keys section
4. Create new API key
5. Copy the key (starts with `gsk_`)

### 3. Run the Application

```bash
# Start Streamlit app
streamlit run environment_workspace.py

# Or with custom port
streamlit run environment_workspace.py --server.port 8080
```

### 4. Configure API Key

- Open the application in your browser (usually `http://localhost:8501`)
- Enter your Groq API key in the sidebar under "Settings"
- Start creating environments!

---

## 📁 Project Structure

```
environment-workspace/
├── environment_workspace.py    # Main application
├── requirements.txt            # Python dependencies
├── workspace_data/            # Auto-created data directory
│   ├── environments.json      # List of environments
│   ├── env-123456.json        # Environment 1 data
│   └── env-789012.json        # Environment 2 data
└── .env                       # Optional: API key storage
```

---

## ⚙️ Environment Variables (Optional)

Create a `.env` file:

```env
GROQ_API_KEY=gsk_your_api_key_here
```

The app will automatically load this on startup.

---

## 🔧 Configuration Options

### Streamlit Config

Create `.streamlit/config.toml`:

```toml
[theme]
primaryColor = "#667eea"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"

[server]
port = 8501
enableCORS = false
enableXsrfProtection = true
```

### Change Groq Model

Edit `environment_workspace.py` line 24:

```python
# Options:
GROQ_MODEL = "mixtral-8x7b-32768"        # Default - Fast & balanced
GROQ_MODEL = "llama-3.1-8b-instant"      # Faster, less capable
GROQ_MODEL = "llama-3.1-70b-versatile"   # More powerful, slower
```

---

## 🐛 Troubleshooting

### Import Errors

**Problem:** `ModuleNotFoundError: No module named 'streamlit'`

**Solution:**
```bash
pip install streamlit
# Or
pip install -r requirements.txt
```

### API Key Issues

**Problem:** "Groq API key not configured"

**Solution:**
1. Check API key is entered in Settings sidebar
2. Verify key starts with `gsk_`
3. Test key at console.groq.com

### Port Already in Use

**Problem:** `OSError: [Errno 48] Address already in use`

**Solution:**
```bash
# Use different port
streamlit run environment_workspace.py --server.port 8502

# Or kill existing process
lsof -ti:8501 | xargs kill
```

### Data Not Persisting

**Problem:** Environments disappear after restart

**Solution:**
- Check `workspace_data/` directory exists
- Verify file permissions
- Don't delete JSON files manually

---

## 📊 Features Overview

### ✅ Implemented Features

- ✅ Multiple environment management
- ✅ Persistent data storage (JSON files)
- ✅ Chat interface with Groq AI
- ✅ File upload and context management
- ✅ Document generation (MOM, Notes, Risks)
- ✅ Markdown ↔ Text conversion
- ✅ Download documents (.md, .txt)
- ✅ Version history tracking
- ✅ Auto-timestamping

### 🔜 Coming Soon (Easy to Add)

- PDF export
- DOCX export
- Advanced search
- Collaborative features
- Cloud storage integration

---

## 🎯 Usage Examples

### 1. Create Environment

```python
# Run the app
streamlit run environment_workspace.py

# In browser:
1. Enter environment name (e.g., "Q4 Planning")
2. Click "Create"
3. Click "Open"
```

### 2. Upload Files & Generate MOM

```python
# In the app:
1. Go to "Uploaded Files" tab
2. Upload meeting transcript or notes
3. Go to "Chat & Generate" tab
4. Click "Meeting Minutes (MOM)"
5. Document generated automatically!
```

### 3. Update Document via Chat

```python
# In chat:
"Update the MOM to add a section about Q4 budget allocation"

# AI updates the document
# New version created automatically
```

---

## 🚀 Deployment

### Deploy to Streamlit Cloud (Free)

1. **Push to GitHub:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/username/repo.git
   git push -u origin main
   ```

2. **Deploy:**
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Click "New app"
   - Connect GitHub repo
   - Add secrets (API key) in Advanced settings
   - Deploy!

3. **Add Secrets:**
   ```toml
   # In Streamlit Cloud > App Settings > Secrets
   GROQ_API_KEY = "gsk_your_key_here"
   ```

### Deploy to Heroku

1. **Create `Procfile`:**
   ```
   web: streamlit run environment_workspace.py --server.port $PORT
   ```

2. **Deploy:**
   ```bash
   heroku create your-app-name
   heroku config:set GROQ_API_KEY=gsk_your_key
   git push heroku main
   ```

### Deploy with Docker

1. **Create `Dockerfile`:**
   ```dockerfile
   FROM python:3.10-slim
   
   WORKDIR /app
   
   COPY requirements.txt .
   RUN pip install -r requirements.txt
   
   COPY . .
   
   EXPOSE 8501
   
   CMD ["streamlit", "run", "environment_workspace.py", "--server.port=8501"]
   ```

2. **Build & Run:**
   ```bash
   docker build -t environment-workspace .
   docker run -p 8501:8501 -e GROQ_API_KEY=your_key environment-workspace
   ```

---

## 🔐 Security Best Practices

### 1. Never Commit API Keys

```bash
# Add to .gitignore
.env
*.json
workspace_data/
__pycache__/
*.pyc
```

### 2. Use Environment Variables

```python
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('GROQ_API_KEY')
```

### 3. Validate User Input

```python
# Already implemented in the code
if not api_key:
    raise ValueError("API key not configured")
```

---

## 📈 Performance Tips

### 1. Limit Chat History

```python
# In render_chat_tab(), line ~380
messages = [{"role": m["role"], "content": m["content"]} 
           for m in st.session_state.chat_messages[-5:]]  # Only last 5
```

### 2. Cache API Responses

```python
@st.cache_data(ttl=3600)
def cached_groq_call(prompt, api_key):
    return GroqAPI.chat([{"role": "user", "content": prompt}], "", api_key)
```

### 3. Compress Large Files

```python
import gzip

# Before saving
compressed = gzip.compress(json.dumps(data).encode())
```

---

## 🧪 Testing

### Manual Testing Checklist

- [ ] Create environment
- [ ] Upload files
- [ ] Generate MOM
- [ ] Generate Notes
- [ ] Generate Risks
- [ ] Update document via chat
- [ ] Download .md file
- [ ] Download .txt file
- [ ] Delete environment
- [ ] Switch between environments

### Automated Testing (Optional)

```python
# test_environment_workspace.py
import pytest
from environment_workspace import convert_to_markdown, convert_markdown_to_text

def test_markdown_conversion():
    text = "* Item one\n* Item two"
    md = convert_to_markdown(text)
    assert "* Item one" in md
    
def test_text_conversion():
    md = "## Heading\n**Bold**"
    text = convert_markdown_to_text(md)
    assert "##" not in text
    assert "**" not in text
```

Run tests:
```bash
pip install pytest
pytest test_environment_workspace.py
```

---

## 🆘 Common Issues & Solutions

### Issue 1: Streamlit Won't Start

```bash
# Check Python version (needs 3.8+)
python --version

# Reinstall Streamlit
pip uninstall streamlit
pip install streamlit
```

### Issue 2: Data Not Saving

```bash
# Check directory permissions
ls -la workspace_data/

# Create manually if needed
mkdir -p workspace_data
chmod 755 workspace_data
```

### Issue 3: API Rate Limits

```python
# Add retry logic (in GroqAPI.chat)
import time

for attempt in range(3):
    try:
        response = requests.post(GROQ_API_URL, ...)
        return response.json()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 429:
            time.sleep(2 ** attempt)  # Exponential backoff
        else:
            raise
```

---

## 🎓 Next Steps

1. **Customize:**
   - Change theme colors
   - Add custom document templates
   - Modify UI layout

2. **Extend:**
   - Add PDF export
   - Integrate with Google Drive
   - Add user authentication

3. **Scale:**
   - Deploy to production
   - Add database backend
   - Implement caching

---

## 📚 Additional Resources

- [Streamlit Documentation](https://docs.streamlit.io)
- [Groq API Docs](https://console.groq.com/docs)
- [Python Requests Tutorial](https://requests.readthedocs.io)
- [Markdown Guide](https://www.markdownguide.org)

---

## 💡 Pro Tips

1. **Use Streamlit Secrets** for production API keys
2. **Enable caching** for API calls to save costs
3. **Add logging** to track errors
4. **Use st.spinner()** for better UX during long operations
5. **Test locally** before deploying

---

**Happy coding! 🚀**

For questions or issues, check the Streamlit community forum or Groq documentation.
