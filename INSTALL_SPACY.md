# Installing spaCy for AURORA ML Features

## Prerequisites

### Step 1: Install Visual Studio Build Tools

**Download Link**: https://visualstudio.microsoft.com/downloads/

1. Scroll down to "All Downloads"
2. Expand "Tools for Visual Studio"
3. Download **"Build Tools for Visual Studio 2022"**

**During Installation:**
1. Select **"Desktop development with C++"**
2. On the right side, ensure these are checked:
   - MSVC v143 - VS 2022 C++ x64/x86 build tools
   - Windows 10/11 SDK
   - C++ CMake tools for Windows
3. Click **Install** (takes 15-30 minutes)

### Step 2: Install spaCy

After Build Tools are installed, run:

```powershell
cd backend
.\venv\Scripts\activate
pip install spacy scikit-learn numpy
```

### Step 3: Download Language Model

```powershell
python -m spacy download en_core_web_sm
```

### Step 4: Verify Installation

```powershell
python -c "import spacy; nlp = spacy.load('en_core_web_sm'); print('✓ spaCy installed successfully!')"
```

---

## Alternative: Try Installing Without Build Tools

Sometimes pre-built wheels are available. Let me try:

```powershell
pip install spacy --prefer-binary
```

If this fails, you MUST install Build Tools.

---

## After spaCy is Installed

1. Train the ML model:
```powershell
python -m app.ml.model_trainer
```

2. Start the backend:
```powershell
python -m app.main
```

---

## What to Do Now

**Option A**: Install Build Tools (recommended for full ML)
- Follow Step 1 above
- Then I'll install spaCy

**Option B**: Skip spaCy for now
- System works with rule-based (70-80% accuracy)
- Add ML later when needed

**Which would you like to do?**
