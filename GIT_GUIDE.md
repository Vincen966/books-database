# 📘 Git/GitHub Setup Guide

Guida completa per pubblicare Books Database su GitHub.

---

## ✅ Prerequisiti

### 1. Git Installato

**Verifica installazione:**
```bash
git --version
# Output atteso: git version 2.x.x
```

**Se non installato:**
- Windows: https://git-scm.com/download/win
- Linux: `sudo apt install git`
- macOS: `brew install git`

### 2. Account GitHub

Se non hai un account:
1. Vai su https://github.com/signup
2. Registrati gratuitamente
3. Verifica email

### 3. Git Configuration

```bash
# Configura nome e email
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Verifica
git config --list
```

---

## 🚀 METODO 1: Script Automatico (Windows)

### Passo 1: Inizializza Repository

```bash
# Esegui script automatico
git_setup.bat
```

Lo script:
- ✅ Inizializza repository
- ✅ Aggiunge tutti i file
- ✅ Crea commit iniziale
- ✅ Configura branch main

### Passo 2: Crea Repository su GitHub

1. Vai su: https://github.com/new
2. **Repository name**: `books-database`
3. **Description**: `Complete Books Database Management System with Dashboard and CLI`
4. **Visibility**: 
   - ✅ **Public** (consigliato per portfolio)
   - o Private (se preferisci)
5. **NON selezionare**:
   - ❌ Add README
   - ❌ Add .gitignore
   - ❌ Choose license
6. Click **Create repository**

### Passo 3: Push su GitHub

```bash
# Esegui script push
git_push.bat

# Inserisci username quando richiesto
# Il repository verrà pubblicato automaticamente
```

---

## 🔧 METODO 2: Manuale (Cross-platform)

### Passo 1: Inizializza Git

```bash
# Vai nella directory progetto
cd C:\Users\utente\progetto_books

# Inizializza repository
git init

# Verifica branch
git branch
# Se non è 'main', rinomina:
git branch -M main
```

### Passo 2: Staging e Commit

```bash
# Aggiungi tutti i file
git add .

# Verifica cosa verrà committato
git status

# Output atteso:
# On branch main
# Changes to be committed:
#   new file: scraper.py
#   new file: models.py
#   ... (26 file totali)

# Crea commit iniziale
git commit -m "Initial commit: Books Database v1.0.0

Complete project including:
- Web scraper (999 books)
- SQLite database with SQLAlchemy
- Streamlit dashboard (6 pages)
- CLI tool (6 commands)
- Test suite (11/11 passing)
- Complete documentation (12 files)
- Export system (CSV/JSON/MD)
- Analytics engine"

# Verifica commit
git log --oneline
```

### Passo 3: Crea Repository GitHub

**Via Web:**
1. https://github.com/new
2. Nome: `books-database`
3. Public/Private
4. Create repository

**Via GitHub CLI (opzionale):**
```bash
# Installa GitHub CLI: https://cli.github.com/
gh repo create books-database --public --source=. --remote=origin --push
```

### Passo 4: Collega e Push

```bash
# Aggiungi remote
git remote add origin https://github.com/YOUR-USERNAME/books-database.git

# Verifica remote
git remote -v

# Push
git push -u origin main
```

---

## 🔐 Autenticazione GitHub

### Problema: "Authentication failed"

**Soluzione 1: Personal Access Token (PAT)**

1. **Genera PAT:**
   - GitHub → Settings → Developer settings
   - Personal access tokens → Tokens (classic)
   - Generate new token
   - Scopes: `repo` (full control)
   - Generate token
   - **Copia il token** (non potrai vederlo di nuovo!)

2. **Usa PAT come password:**
   ```bash
   git push -u origin main
   # Username: your-username
   # Password: <incolla PAT>
   ```

**Soluzione 2: SSH Keys**

```bash
# Genera chiave SSH
ssh-keygen -t ed25519 -C "your.email@example.com"

# Copia chiave pubblica
# Windows:
type %USERPROFILE%\.ssh\id_ed25519.pub
# Linux/macOS:
cat ~/.ssh/id_ed25519.pub

# Aggiungi a GitHub:
# Settings → SSH and GPG keys → New SSH key
# Incolla chiave pubblica

# Cambia remote URL
git remote set-url origin git@github.com:YOUR-USERNAME/books-database.git

# Push
git push -u origin main
```

---

## 📝 Dopo il Push

### Verifica Repository

1. **Vai al repository:**
   ```
   https://github.com/YOUR-USERNAME/books-database
   ```

2. **Dovresti vedere:**
   - ✅ README.md renderizzato
   - ✅ 26 file visibili
   - ✅ Badge colorati
   - ✅ Descrizione completa

### Configura Repository

#### Topics/Tags
Settings → Code and automation → Topics
```
python
streamlit
web-scraping
data-analysis
sqlite
beautifulsoup
dashboard
cli-tool
data-visualization
books
```

#### About Section
Add description:
```
📚 Complete Books Database Management System with interactive dashboard, CLI tool, and analytics. Features web scraping, SQLite database, Streamlit UI, export capabilities, and comprehensive testing.
```

Add website: URL dashboard live (se deployato)

#### Social Preview
Settings → General → Social preview
- Carica immagine screenshot dashboard (1280x640)

---

## 🎨 Personalizza README.md

### Aggiungi Screenshot

1. **Crea screenshots:**
   - Dashboard Overview
   - CLI Terminal output
   - Analytics charts

2. **Aggiungi al README:**
   ```markdown
   ## 📸 Screenshots

   ### Dashboard Overview
   ![Dashboard](docs/images/dashboard.png)

   ### CLI Tool
   ![CLI](docs/images/cli.png)
   ```

3. **Push immagini:**
   ```bash
   mkdir docs/images
   # Copia screenshot in docs/images/
   git add docs/images/
   git commit -m "Add screenshots"
   git push
   ```

### Aggiungi Badge Extra

```markdown
![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-red.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)
![Tests](https://img.shields.io/badge/Tests-11%2F11%20passing-brightgreen.svg)
![Coverage](https://img.shields.io/badge/Coverage-84%25-green.svg)
![Status](https://img.shields.io/badge/Status-Production%20Ready-success.svg)
```

---

## 🔄 Workflow Successivi

### Nuovo Feature Branch

```bash
# Crea branch
git checkout -b feature/nome-feature

# Lavora sul feature
# ... modifica file ...

# Commit
git add .
git commit -m "Add: nuova feature"

# Push branch
git push origin feature/nome-feature

# Crea Pull Request su GitHub
```

### Update Repository

```bash
# Modifica file
# ... edit ...

# Stage changes
git add file1.py file2.py

# Commit
git commit -m "Fix: descrizione fix"

# Push
git push
```

### Tag Release

```bash
# Crea tag
git tag -a v1.0.0 -m "Release v1.0.0 - Initial production release"

# Push tags
git push --tags

# Su GitHub: Releases → Create new release
```

---

## 🎯 GitHub Features da Usare

### 1. Issues
Per tracciare bug e feature requests
```
https://github.com/YOUR-USERNAME/books-database/issues
```

### 2. Projects
Kanban board per organizzare lavoro
```
https://github.com/YOUR-USERNAME/books-database/projects
```

### 3. Wiki
Documentazione estesa
```
https://github.com/YOUR-USERNAME/books-database/wiki
```

### 4. GitHub Pages
Hosting documentazione HTML
```
Settings → Pages → Source: main branch / docs folder
```

### 5. Actions (CI/CD)
```yaml
# .github/workflows/tests.yml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
      - run: pip install -r requirements.txt
      - run: python test_scraper.py
```

---

## 📊 Repository Visibility

### Public Repository
**Vantaggi:**
- ✅ Portfolio professionale
- ✅ Community contributions
- ✅ GitHub Stars/Forks
- ✅ SEO visibility
- ✅ Free CI/CD minutes

**Svantaggi:**
- ❌ Codice visibile a tutti

### Private Repository
**Vantaggi:**
- ✅ Codice privato
- ✅ Collaboratori selezionati

**Svantaggi:**
- ❌ Non conta per portfolio
- ❌ CI/CD limitato (piano free)

---

## 🆘 Troubleshooting

### Error: "fatal: not a git repository"
```bash
# Sei nella directory giusta?
cd C:\Users\utente\progetto_books
git init
```

### Error: "remote origin already exists"
```bash
# Rimuovi e ri-aggiungi
git remote remove origin
git remote add origin https://github.com/USER/books-database.git
```

### Error: "refusing to merge unrelated histories"
```bash
# Pull con allow-unrelated-histories
git pull origin main --allow-unrelated-histories
```

### Large files warning
```bash
# Se database troppo grande (>100MB)
# Aggiungi a .gitignore:
echo "books_database.db" >> .gitignore
git rm --cached books_database.db
git commit -m "Remove database from tracking"

# Users scaricheranno DB separatamente
```

---

## 🎊 Checklist Finale

Prima di pubblicare, verifica:

- [ ] README.md completo e formattato
- [ ] LICENSE presente
- [ ] .gitignore corretto
- [ ] requirements.txt aggiornato
- [ ] Test passano (11/11)
- [ ] Database escluso se >50MB
- [ ] No credenziali nel codice
- [ ] Commit message chiaro
- [ ] Branch main aggiornato

---

## 🚀 Repository Template

Dopo pubblicazione, puoi renderlo template:
1. Settings → General
2. Template repository ☑️
3. Altri potranno usarlo come base

---

## 📞 Supporto

- GitHub Docs: https://docs.github.com
- Git Docs: https://git-scm.com/doc
- Stack Overflow: tag `git`, `github`

---

**Buona pubblicazione!** 🎉
