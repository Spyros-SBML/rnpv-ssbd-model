# Οδηγός Deployment στο Streamlit Community Cloud

Ένας πλήρης βήμα-βήμα οδηγός για να μετατρέψεις την τοπική εφαρμογή σου σε **public web app** με URL που μπορείς να μοιραστείς με οποιονδήποτε.

**Συνολικός χρόνος**: 15-25 λεπτά (την πρώτη φορά). Μετά, κάθε ενημέρωση γίνεται σε δευτερόλεπτα.

**Κόστος**: 0 € (Streamlit Community Cloud + GitHub Free).

---

## Επισκόπηση της διαδικασίας

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  rNPV_App       │ ──► │  GitHub repo    │ ──► │ Streamlit Cloud │
│  (τοπικός φάκ.) │     │  (public)       │     │  (public URL)   │
└─────────────────┘     └─────────────────┘     └─────────────────┘
       Step 1                  Step 2                  Step 3
```

---

## Στάδιο 1 — Δημιουργία GitHub repository

### 1.1 Δημιουργία λογαριασμού GitHub (αν δεν έχεις ήδη)

Πήγαινε στο **[github.com](https://github.com)** και πάτα **"Sign up"** πάνω δεξιά.

- Username: π.χ. `karakitsios` ή ό,τι θες
- Email: το email σου
- Password: ισχυρό κωδικό

Επιβεβαίωση μέσω email και είσαι έτοιμος.

### 1.2 Εγκατάσταση GitHub Desktop (συνιστάται για non-developers)

Για να αποφύγεις command line, κατέβασε το **GitHub Desktop**:

🔗 **https://desktop.github.com**

- Κατέβασε για Windows
- Εγκατάστησε με τις default ρυθμίσεις
- Στο πρώτο launch, κάνε sign in με τον GitHub λογαριασμό σου

### 1.3 Δημιουργία νέου repository

Στο GitHub Desktop:

1. Από το menu: **File → New repository...**
2. Συμπλήρωσε:
   - **Name**: `rnpv-ssbd-model` (ή ό,τι προτιμάς, μόνο πεζά γράμματα και παύλες)
   - **Description**: `Interactive rNPV model for SSbD/NAMs strategic valuation in EU chemical industry`
   - **Local path**: `Browse...` → επίλεξε τον φάκελο **πάνω από** το `rNPV_App` (δηλαδή `C:\Users\spyro\Documents\Claude\Projects\MBA Thesis`)
   - **Initialize this repository with a README**: ❌ ΟΧΙ (έχουμε ήδη)
   - **Git ignore**: None (έχουμε ήδη .gitignore)
   - **License**: `MIT License` (συνιστάται — επιτρέπει σε άλλους να δουν/χρησιμοποιήσουν τον κώδικα)
3. Πάτα **Create repository**

⚠️ **ΣΗΜΑΝΤΙΚΟ**: Μετά τη δημιουργία, μετονόμασε το folder στον τοπικό σου σωστά. Εναλλακτικά, στο **βήμα 2 του Local path**, βάλε απευθείας το path του `rNPV_App` φακέλου.

**Εναλλακτικός τρόπος (πιο ασφαλής)**: Δημιούργησε το repo απευθείας στο **rNPV_App** φάκελο:
- Local path: `C:\Users\spyro\Documents\Claude\Projects\MBA Thesis\rNPV_App`
- GitHub Desktop θα ζητήσει να επιβεβαιώσεις ότι θες να το κάνεις σ'αυτόν τον φάκελο — πάτα **Yes**.

### 1.4 Πρώτο commit & push

Στο GitHub Desktop, μετά τη δημιουργία θα δεις όλα τα αρχεία (`app.py`, `model.py`, κ.α.) στη λίστα αριστερά:

1. Κάτω αριστερά υπάρχει πεδίο **Summary** → γράψε: `Initial commit — rNPV model app`
2. Πάτα το μπλε κουμπί **"Commit to main"**
3. Πάνω δεξιά εμφανίζεται κουμπί **"Publish repository"** → πάτα το
4. Στο popup:
   - **Name**: `rnpv-ssbd-model` (το ίδιο)
   - **Description**: ίδια
   - **❌ Keep this code private**: ΞΕΤΣΕΚΑΡΕ το checkbox (ΠΡΕΠΕΙ να είναι public για τη δωρεάν Streamlit Cloud)
5. Πάτα **Publish Repository**

✅ **Το repo σου είναι τώρα δημόσιο** στη διεύθυνση: `https://github.com/[username]/rnpv-ssbd-model`

---

## Στάδιο 2 — Deployment στο Streamlit Community Cloud

### 2.1 Σύνδεση στο Streamlit Cloud

Πήγαινε στο **[share.streamlit.io](https://share.streamlit.io)**

Πάτα **"Sign up"** ή **"Continue with GitHub"** πάνω δεξιά.

Θα σε πάει στο GitHub για να εγκρίνεις πρόσβαση. Πάτα **"Authorize Streamlit"**.

### 2.2 Νέα εφαρμογή

Μετά το login, στο dashboard του Streamlit Cloud θα δεις κουμπί **"Create app"** (ή **"New app"**) — πάνω δεξιά, μπλε χρώμα.

Πάτα το.

### 2.3 Επιλογή repository

Εμφανίζεται φόρμα με 3 επιλογές πηγής:
- **Deploy a public app from GitHub** ← επίλεξε αυτό
- (άλλες επιλογές)

Συμπλήρωσε:

| Πεδίο | Τιμή |
|---|---|
| **Repository** | `[username]/rnpv-ssbd-model` (επιλέγεις από drop-down) |
| **Branch** | `main` |
| **Main file path** | `app.py` |
| **App URL (custom subdomain)** | π.χ. `karakitsios-rnpv` (θα γίνει `karakitsios-rnpv.streamlit.app`) |

### 2.4 Advanced settings (προαιρετικό)

Κάτω από τη φόρμα υπάρχει **"Advanced settings ▾"** — πάτα το για:
- **Python version**: επίλεξε `3.11` (πιο σταθερή από την default)
- **Secrets**: ΑΦΗΣΕ ΚΕΝΟ (η app μας δεν χρειάζεται secrets)

### 2.5 Deploy!

Πάτα το μπλε κουμπί **"Deploy!"** κάτω δεξιά.

Θα δεις το build log να τρέχει live:
```
[19:32:18] 🚀 Starting up repository...
[19:32:21] 📦 Cloning repository...
[19:32:24] 📦 Installing dependencies from requirements.txt...
[19:34:01] ✅ Successfully installed packages
[19:34:03] 🎈 Your app is live!
```

⏱️ **Διάρκεια**: 3-7 λεπτά την πρώτη φορά (download + install όλων των packages).

---

## Στάδιο 3 — Μοιράσου το URL

Όταν το deployment ολοκληρωθεί, η εφαρμογή ανοίγει αυτόματα στο νέο URL:

🔗 **https://karakitsios-rnpv.streamlit.app**

Αυτό το URL μπορείς να:
- Στείλεις σε email
- Βάλεις στο CV / LinkedIn σου
- Παρουσιάσεις στους εξεταστές
- Στείλεις σε industry contacts

✅ **Λειτουργεί από οποιαδήποτε συσκευή** (laptop, tablet, κινητό), από οπουδήποτε στον κόσμο, χωρίς εγκατάσταση.

---

## Bonus — Future updates

Όποτε αλλάζεις κάτι στον κώδικα τοπικά:

1. Άνοιξε **GitHub Desktop**
2. Δες τις αλλαγές αριστερά
3. Γράψε σύντομο **Summary** (π.χ. `Updated commodity defaults`)
4. Πάτα **Commit to main**
5. Πάνω δεξιά **Push origin**

🚀 Το Streamlit Cloud το ανιχνεύει αυτόματα και κάνει re-deploy σε ~30 δευτερόλεπτα. Δεν χρειάζεται καμία άλλη ενέργεια.

---

## Συχνά προβλήματα

### ❓ "ModuleNotFoundError" στο deployment
**Λύση**: Λείπει κάποιο package από το `requirements.txt`. Πρόσθεσέ το, push, και θα γίνει re-deploy.

### ❓ "App is over the resource limits"
**Λύση**: Η δωρεάν tier δίνει ~1 GB RAM. Η δική μας app χρησιμοποιεί ~150 MB οπότε δεν θα έχεις πρόβλημα. Αν εμφανιστεί, restart την app από το Streamlit Cloud dashboard (3 dots → Reboot).

### ❓ Δεν εμφανίζεται το repo στη λίστα στο Streamlit Cloud
**Λύση**: Πιθανώς το repo είναι private. Πήγαινε στο GitHub → Settings → Danger Zone → Change repository visibility → Make public.

### ❓ App "sleeps" όταν δεν τη χρησιμοποιεί κανείς
**Λύση**: Μετά από ~7 ημέρες αδράνειας, η Streamlit βάζει την app σε sleep. Ο πρώτος επισκέπτης τη "ξυπνά" σε ~30 δευτερόλεπτα. Για να αποφύγεις αυτό, υπάρχει το **"Streamlit Apps Awake"** add-on (δωρεάν με 3rd-party services). Συνήθως δεν χρειάζεται για demo περίπτωση.

### ❓ Θέλω να αφαιρέσω την εφαρμογή
**Λύση**: Streamlit Cloud dashboard → 3 dots δίπλα στην app → **Delete app**.

---

## Όρια του Streamlit Community Cloud (free tier)

| Στοιχείο | Όριο |
|---|---|
| Apps ανά λογαριασμό | 1 (ή έως 3 αν είσαι σε education) |
| RAM | 1 GB |
| CPU | 1 vCPU |
| Storage | 1 GB |
| Bandwidth | Unlimited (μέσα σε reasonable use) |
| Custom domain | ❌ (μόνο `*.streamlit.app`) |

Για τη δική μας app είναι περισσότερα από αρκετά.

---

## Εναλλακτικές πλατφόρμες

Αν για κάποιο λόγο δεν θες Streamlit Cloud:

| Πλατφόρμα | Πλεονεκτήματα | Μειονεκτήματα |
|---|---|---|
| **Hugging Face Spaces** | Δωρεάν, public URL, χωρίς GitHub | Πιο data-science focused |
| **Render.com** | Δωρεάν tier, custom domain | Πιο τεχνικό setup |
| **Railway** | Πολύ απλό deployment | Δωρεάν tier περιορισμένο |
| **Fly.io** | Global edge deployment | Πιο τεχνικό |

Για τη δική σου περίπτωση **Streamlit Cloud είναι η καλύτερη επιλογή**.

---

## Ερωτήσεις ασφαλείας

**Q: Θα δουν όλοι τον κώδικα μου;**
A: Ναι (public repo). Αυτό είναι κανονικό για academic projects και actually επιθυμητό για διαφάνεια στην MBA σου εργασία.

**Q: Μπορεί κάποιος να χρησιμοποιήσει την app μου χωρίς άδεια;**
A: Με την MIT License (που πρότεινα) επιτρέπεται. Αν θες restrictive license, διάλεξε CC BY-NC-SA ή Apache-2.0.

**Q: Τι αν βάλω confidential δεδομένα στις calibrated παραμέτρους;**
A: ΜΗΝ τα κάνεις commit στο public repo! Χρησιμοποίησε το `.streamlit/secrets.toml` (ήδη στο `.gitignore`) ή κράτα τις τιμές μόνο τοπικά.

---

Σπύρος Καρακίτσιος · spyros.karakitsios@gmail.com
