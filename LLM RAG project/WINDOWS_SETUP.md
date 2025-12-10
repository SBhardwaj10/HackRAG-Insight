# Windows Setup Guide - Complete Beginner

This guide will help you run this project on Windows **from scratch** (nothing installed).

---

## Part 1: Install Python

### Step 1: Download Python

1. Open your web browser
2. Go to: **https://www.python.org/downloads/**
3. Click the yellow button: **"Download Python 3.12.x"** (or latest version)
4. Save the file to your Downloads folder

### Step 2: Install Python

1. Open your **Downloads** folder
2. Double-click the file: `python-3.12.x-amd64.exe`
3. **IMPORTANT**: Check the box that says **"Add Python to PATH"** ✅
4. Click **"Install Now"**
5. Wait for installation to complete (1-2 minutes)
6. Click **"Close"**

### Step 3: Verify Python Installation

1. Press `Windows Key + R`
2. Type: `cmd` and press Enter
3. In the black window (Command Prompt), type:
   ```cmd
   python --version
   ```
4. You should see: `Python 3.12.x`

If you see this, Python is installed correctly! ✅

---

## Part 2: Get OpenAI API Key

### Step 1: Create OpenAI Account

1. Go to: **https://platform.openai.com/**
2. Click **"Sign Up"** (top right)
3. Create account with your email
4. Verify your email

### Step 2: Get API Key

1. Login to: **https://platform.openai.com/**
2. Click on your name (top right)
3. Click **"API Keys"** (or go to: https://platform.openai.com/api-keys)
4. Click **"Create new secret key"**
5. Give it a name: `RAG Project`
6. Click **"Create secret key"**
7. **COPY the key** (starts with `sk-proj-...`)
8. **SAVE IT** somewhere safe (Notepad) - you won't see it again!

### Step 3: Add Credits (If Needed)

1. Go to: **https://platform.openai.com/usage**
2. If you don't have credits, click **"Add payment method"**
3. Add $5-10 for testing (this project uses very little)

---

## Part 3: Setup the Project

### Step 1: Copy Project Folder

1. Copy the entire **"LLM RAG project"** folder
2. Paste it somewhere easy to find, like:
   - `C:\Users\YourName\Documents\LLM RAG project`
   - Or Desktop: `C:\Users\YourName\Desktop\LLM RAG project`

### Step 2: Open Command Prompt in Project Folder

**Method 1: Easy Way**
1. Open the project folder in File Explorer
2. Click on the **address bar** at the top (where it shows the path)
3. Type: `cmd` and press Enter
4. Command Prompt opens in that folder ✅

**Method 2: Manual Way**
1. Press `Windows Key + R`
2. Type: `cmd` and press Enter
3. Type this (replace with YOUR path):
   ```cmd
   cd C:\Users\YourName\Documents\LLM RAG project
   ```
4. Press Enter

You should now see the folder path in Command Prompt.

### Step 3: Create Virtual Environment

In the Command Prompt window, type:

```cmd
python -m venv venv
```

Press Enter and wait (10-20 seconds). This creates a folder called `venv`.

### Step 4: Activate Virtual Environment

Type this:

```cmd
venv\Scripts\activate
```

Press Enter.

You should now see **(venv)** at the start of the line. ✅

**If you get an error**, do this:
1. Close Command Prompt
2. Right-click **Windows Start Button**
3. Click **"Windows PowerShell (Admin)"** or **"Terminal (Admin)"**
4. Type this:
   ```powershell
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   ```
5. Type `Y` and press Enter
6. Close PowerShell
7. Go back to **Step 2** and try again

### Step 5: Install Dependencies

Make sure you see **(venv)** at the start.

Type this:

```cmd
pip install -r requirements.txt
```

Press Enter.

**This will take 2-5 minutes.** You'll see lots of text. Wait until it's done and you see the command prompt again.

### Step 6: Configure API Key

**Method 1: Create .env File (Recommended)**

1. Open **Notepad** (search for it in Start Menu)
2. Type exactly this (replace with YOUR key):
   ```
   OPENAI_API_KEY=sk-proj-your-actual-key-here
   ```
3. Click **File → Save As**
4. Navigate to your project folder
5. In **"File name"**, type: `.env` (with the quotes!)
6. Change **"Save as type"** to: **All Files**
7. Click **Save**

**Method 2: Quick Way (works only for current session)**

In Command Prompt, type:
```cmd
set OPENAI_API_KEY=sk-proj-your-actual-key-here
```
(Replace with your actual key)

---

## Part 4: Run the Application

### Step 1: Start the App

Make sure:
- Command Prompt is open in project folder
- Virtual environment is active (you see `(venv)`)
- You configured API key

Type this:

```cmd
streamlit run app.py
```

Press Enter.

Wait 5-10 seconds...

### Step 2: Open in Browser

The app will automatically open in your browser at:
```
http://localhost:8501
```

If it doesn't open automatically:
1. Open your web browser (Chrome, Edge, Firefox)
2. Type in address bar: `http://localhost:8501`
3. Press Enter

You should see: **"Documentation Q&A System"** 🎉

---

## Part 5: Use the Application

### First Time: Build Index

1. You'll see a warning: **"No index found. Build the index first!"**
2. Click the button: **"Build Index Now"**
3. Wait 10-30 seconds while it processes documents
4. You'll see: **"Index built! X chunks from Y documents"**

### Ask Questions

1. Type your question in the text box
2. Click **"Ask"**
3. Wait 2-5 seconds
4. See the answer with sources!

### Example Questions to Try

- What is the purpose of this service?
- How do I run this service?
- What does the status_code column represent?

---

## Part 6: Stopping the Application

To stop the app:

1. Go to the Command Prompt window
2. Press: `Ctrl + C`
3. The app will stop

To close everything:
- Type: `deactivate` and press Enter (exits virtual environment)
- Type: `exit` and press Enter (closes Command Prompt)

---

## Part 7: Running Again (Next Time)

After the first setup, here's what you do each time:

1. **Open Command Prompt in project folder** (see Part 3, Step 2)

2. **Activate virtual environment:**
   ```cmd
   venv\Scripts\activate
   ```

3. **Run the app:**
   ```cmd
   streamlit run app.py
   ```

4. **Open browser:** http://localhost:8501

That's it! You don't need to build the index again unless you add new documents.

---

## Common Problems and Solutions

### Problem 1: "Python is not recognized"

**Solution:**
- You forgot to check "Add Python to PATH" during installation
- Uninstall Python (Control Panel → Programs)
- Reinstall Python and CHECK the box "Add Python to PATH"

### Problem 2: "Cannot activate virtual environment"

**Solution:**
1. Open PowerShell **as Administrator**
2. Run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`
3. Type `Y` and press Enter
4. Try activating again

### Problem 3: "OPENAI_API_KEY not set"

**Solution:**
- Make sure `.env` file exists in project folder
- Make sure file is named `.env` not `.env.txt`
- Check the API key is correct (starts with `sk-proj-`)
- Or use: `set OPENAI_API_KEY=your-key-here` in Command Prompt

### Problem 4: "No module named 'streamlit'"

**Solution:**
- Make sure virtual environment is activated (you see `(venv)`)
- Run: `pip install -r requirements.txt` again

### Problem 5: "Port 8501 is already in use"

**Solution:**
1. Press `Ctrl + Shift + Esc` to open Task Manager
2. Find any **Python** processes
3. Right-click → End Task
4. Try running again

### Problem 6: Installation is very slow

**Solution:**
- This is normal if you have slow internet
- Wait patiently (can take 5-10 minutes)
- Don't close the Command Prompt window

### Problem 7: "Invalid API Key" or "Quota Exceeded"

**Solution:**
- Check your API key at: https://platform.openai.com/api-keys
- Make sure you have credits: https://platform.openai.com/usage
- Create a new API key if needed

---

## Quick Reference

**Open Command Prompt in folder:**
- Click address bar → type `cmd` → Enter

**Activate virtual environment:**
```cmd
venv\Scripts\activate
```

**Run the app:**
```cmd
streamlit run app.py
```

**Stop the app:**
- Press `Ctrl + C`

**Deactivate virtual environment:**
```cmd
deactivate
```

---

## Project Structure

```
LLM RAG project/
├── app.py                    # Main application
├── requirements.txt          # Required packages
├── .env                      # Your API key (you create this)
├── .gitignore               # Git ignore file
├── README.md                 # Project documentation
├── docs/                     # Sample documentation
│   ├── README.md
│   ├── HLD.md
│   └── schema.txt
├── src/                      # Source code
│   ├── document_processor.py
│   ├── embeddings.py
│   ├── vector_store.py
│   └── llm_service.py
└── venv/                     # Virtual environment (created)
```

---

## Need More Help?

### Understanding the Error Messages

- If you see red text, read it carefully
- Copy the error message and search on Google
- Most errors are common and have simple fixes

### Testing Step by Step

If something doesn't work:
1. Test Python: `python --version`
2. Test pip: `pip --version`
3. Test activation: `venv\Scripts\activate`
4. Test imports: `python -c "import streamlit"`

---

## What This App Does

This is a **RAG (Retrieval-Augmented Generation)** system that:

1. Reads documentation files from `docs/` folder
2. Breaks them into small chunks
3. Converts chunks to embeddings using OpenAI
4. Stores them in a vector database (FAISS)
5. When you ask a question, finds relevant chunks
6. Sends them to GPT to generate an answer

**Technologies Used:**
- Python (programming language)
- Streamlit (web interface)
- OpenAI (embeddings + GPT)
- FAISS (vector search)

---

## Tips for Success

1. **Read error messages carefully** - they usually tell you what's wrong
2. **Google is your friend** - search for errors you don't understand
3. **Take your time** - follow steps one by one
4. **Save your API key** - you'll need it every time you set up
5. **Keep Command Prompt open** - while using the app

---

## Success Checklist

Before asking for help, make sure:

- [ ] Python installed and working (`python --version`)
- [ ] Virtual environment created (`venv` folder exists)
- [ ] Virtual environment activated (see `(venv)` in prompt)
- [ ] Dependencies installed (`pip list` shows packages)
- [ ] `.env` file created with API key
- [ ] In correct folder (can see `app.py` with `dir` command)

If all checked and still not working, review error messages carefully.

---

**Good luck with your project! 🚀**

If you follow these steps carefully, you'll have it running in 10-15 minutes.
