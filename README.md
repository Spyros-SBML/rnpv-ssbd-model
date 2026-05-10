# rNPV Model App — SSbD / NAMs

Διαδραστική εφαρμογή Streamlit για το οικονομικό μοντέλο rNPV της MBA διπλωματικής εργασίας του Σπύρου Καρακίτσιου (Ευρωπαϊκό Πανεπιστήμιο Κύπρου, 2026).

> **Live demo**: [https://your-app.streamlit.app](https://your-app.streamlit.app) *(αντικατέστησέ το με το δικό σου URL μετά το deployment)*

## Τι κάνει η εφαρμογή

Υλοποιεί όλη τη λογική του Excel workbook (`rNPV_Model_Karakitsios.xlsx`) σε διαδραστική μορφή:

- **Sliders** για όλες τις παραμέτρους (Global, Commodity, Specialty, Scenarios, NAM levels)
- **Real-time recalculation** όταν αλλάζουν οι τιμές
- **4 Tabs**:
  - 📊 **Dashboard**: KPI cards + 3 βασικά διαγράμματα
  - 📋 **Detail**: συγκεντρωτικός πίνακας 16 combos + year-by-year cashflows
  - 🌪️ **Sensitivity**: Tornado διάγραμμα + one-way curves
  - ℹ️ **About**: επεξήγηση μοντέλου και εξισώσεις
- **Greek/English toggle**
- **CSV export** των αποτελεσμάτων

## Δομή αρχείων

```
rNPV_App/
├── app.py                  # Το UI της εφαρμογής (Streamlit)
├── model.py                # Όλη η λογική του μοντέλου (καθαρή Python)
├── requirements.txt        # Python packages που χρειάζονται
├── run.bat                 # Windows launcher
├── run.sh                  # macOS / Linux launcher
├── README.md               # Αυτό το αρχείο
├── DEPLOYMENT_GUIDE.md     # Βήμα-βήμα οδηγός για online deployment
├── LICENSE                 # MIT License
└── .gitignore              # Αρχεία που εξαιρούνται από το Git
```

---

## Α) Τοπική εκτέλεση (στον υπολογιστή σου)

### Προαπαιτούμενα

- **Python 3.9 ή νεότερο**. Αν δεν έχεις, κατέβασε από [python.org](https://www.python.org/downloads/).
  - **Windows**: στην εγκατάσταση τσέκαρε **«Add Python to PATH»**

### Εκκίνηση

**Windows**: Διπλό-κλικ στο **`run.bat`**.

**macOS / Linux**:
```bash
chmod +x run.sh
./run.sh
```

**Manual**:
```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

Η εφαρμογή ανοίγει στο `http://localhost:8501` στον browser σου.

⚠️ Το `localhost` λειτουργεί **μόνο στον δικό σου υπολογιστή**. Για να την μοιραστείς με άλλους, βλ. παρακάτω.

---

## Β) Online deployment (public URL για όλους)

Για να μετατρέψεις την εφαρμογή σε public web app με URL που μπορείς να μοιραστείς:

📘 **Δες τον αναλυτικό οδηγό**: [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)

Σύντομα: GitHub Desktop + [share.streamlit.io](https://share.streamlit.io) → public URL σε ~10 λεπτά, εντελώς δωρεάν.

---

## Customization

Αν θέλεις να αλλάξεις defaults μόνιμα, επεξεργάσου τα `DEFAULT_GLOBAL`, `DEFAULT_COMMODITY`, `DEFAULT_SPECIALTY` στο `model.py`.

Αν θέλεις να προσθέσεις νέο tab ή γράφημα, επεξεργάσου το `app.py` — όλη η λογική UI είναι εκεί.

## License

MIT License — δες το αρχείο [LICENSE](LICENSE).

## Επικοινωνία

Σπύρος Καρακίτσιος · spyros.karakitsios@gmail.com
