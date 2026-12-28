# End-to-End Marketing-, Vertriebs- & Produktanalyse (EdTech)

Umfassendes Analytics-Projekt für eine Online-Programmierschule (**ITCareerHub**): von der Bereinigung von CRM- und Werbedaten über explorative Analysen, Unit Economics und Hypothesentests bis hin zu einem interaktiven Tableau-Dashboard und einer Abschlusspräsentation.

* **Interaktives Dashboard (Tableau Public):** [Final Project — Ads](https://public.tableau.com/app/profile/anastasiia.dubovyk/viz/FinalProject_17820707959240/Ads)
* **Dashboard-Datei:** `Final Project.twbx` (Ansichten: *Overview*, *Managers*, *Calls*, *Advertising*; Zeitraum `2023–2024`)
* **Abschlusspräsentation:** `Final Project Anastasiia Dubovyk.pdf`

---

## Projektstruktur

* `01_contacts_cleaning.ipynb` — Bereinigung der Kontakttabelle, Deduplizierung und Speicherung des ID-Mappings (`contacts_mapping.pkl`)
* `02_calls_cleaning.ipynb` — Bereinigung der Anrufdaten, Neuverknüpfung von Kontakten, Prüfung zeitlicher Überschneidungen und Kennzeichnung erfolgreicher Anrufe
* `03_spend_cleaning.ipynb` — Bereinigung der Werbeausgaben, Entfernung von Duplikaten und Nullzeilen sowie Berechnung von `CTR`, `CPM` und `CPC`
* `04_deals_cleaning.ipynb` — Bereinigung der Deals-Tabelle, Normalisierung von Städten und Deutschkenntnissen, Wiederherstellung fehlender Werte und Dokumentation von Anomalien
* `05_analysis.ipynb` — Deskriptive Statistik, Ausreißeranalyse (IQR und Z-Score), Auswertungen nach Kanälen, Vertriebsteam, Produkten, Zahlungsarten und Städten, Zeitreihen sowie statistische Tests
* `06_product_analytics.ipynb` — Berechnung der Unit Economics (gesamt und nach Produkt), Wachstumsszenarien, HADI-Hypothesen und A/B-Testdesign
* `Final Project.twbx` — Interaktives Tableau-Dashboard
* `Final Project Anastasiia Dubovyk.pdf` — Präsentation (13 Folien) mit Pipeline, Ergebnissen, Unit Economics, Hypothesen und Testdesign

---

## Pipeline & Notebooks im Überblick

### 1. Datenbereinigung und Anomalieprüfung (`01`–`04`)
* **`01_contacts_cleaning.ipynb` — Contacts (`18.548` → `18.510` Zeilen):** Entfernung von `38` Business-Duplikaten mit Speicherung der Zuordnung gelöschter IDs zu Master-IDs in `contacts_mapping.pkl`, Standardisierung von Datumsformaten und Spaltennamen (`snake_case`), Ergänzung von `days_to_modify`, Wiederherstellung eines falschen `Contact Owner Name`-Werts über `Deals` sowie Protokollierung von `23` Kontakten, deren erstes Deal-Datum vor dem Kontakt-Erstelldatum liegt.
* **`02_calls_cleaning.ipynb` — Calls (`95.874` → `92.599` Zeilen):** Entfernung der vollständig leeren Spalten `Tag` und `Dialled Number` (100 % fehlende Werte) sowie `Outgoing Call Status` und `Scheduled in CRM`, Löschung von `3.275` Business-Duplikaten, Verknüpfung von `105` Anrufen über `contacts_mapping.pkl`, Auffüllung von `78` fehlenden Gesprächsdauern bei ausgehenden Anrufen mit `0`, Protokollierung von Anrufen ohne `CONTACTID`, nicht abgeglichenen Managern, zeitlich überlappenden Anrufen pro Manager sowie Abend-/Nachtanrufen und Anlage des Merkmals `is_successful` (`28.001` Anrufe bzw. `30,2 %` bei Gesprächsdauer `> 60` Sekunden).
* **`03_spend_cleaning.ipynb` — Spend (`20.779` → `19.579` Zeilen):** Entfernung von `917` vollständigen Duplikaten und `283` Nullzeilen (`Impressions = 0`, `Spend = 0`, `Clicks = 0`) bei Vorhandensein eines nicht-leeren Pendants, Dokumentation fehlender Werte in `Campaign`, `AdGroup` und `Ad` sowie von Klicks ohne Impressionen und Berechnung von `ctr`, `cpm` und `cpc`.
* **`04_deals_cleaning.ipynb` — Deals (`19.822` finale Zeilen):** Entfernung von Zeilen ohne `Id`, Anwendung des Kontakt-Mappings (`35` Datensätze), Löschung von `1.746` Duplikaten mit Status `Lost` und Grund `Duplicate`, Bereinigung fehlerhafter `Lost Reason = 'Duplicate'`- und `Next stream`-Einträge bei echten Studierenden, Entfernung von `23` Business-Duplikaten, Typkonvertierung und URL-Normalisierung, Standardisierung von `212` Varianten des Deutschniveaus auf `A0–C2/Native` sowie Normalisierung der Städtenamen, Auffüllung fehlender Werte in `City`, `Product`, `Education Type` und `Level of Deutsch` über die Kontakthistorie, Wiederherstellung von `28` aus `29` fehlenden `Deal Owner Name`-Einträgen über `Contacts`, Umstellung von `18` `Payment Done`-Einträgen ohne `Months of study` auf `Lost`, Rekonstruktion von `Payment Type`, Ergänzung von `Closing Date Estimated` sowie Dokumentation von Anomalien bei Abschlussdaten, fehlenden Kampagnenkosten, kurzem `SLA < 60` Sekunden und `4` `Reservation`-Einträgen mit Status `Lost`.

### 2. Explorative Analyse (`05_analysis.ipynb`)
* Deskriptive Statistik für numerische und zeitliche Felder sowie Ausreißeranalyse mittels **IQR** und **Z-Score**.
* Zeitreihenanalyse (Deal-Erstellung vs. Anrufe, Abschlussdauer) sowie Auswertungen zu Traffic-Quellen, Lead-Qualität, Verlustgründen, Zahlungsarten, Produkten, Kursdauern, Manager-Performance und Geografie (inklusive Deutschkenntnis-Niveau nach Stadt).
* Statistische Überprüfung von Einflussfaktoren auf Conversion und Traffic-Qualität (`t-test`, Pearson-Korrelation, `Chi-Quadrat-Test`, `p < 0,05`).

### 3. Produktanalyse, Unit Economics & Experimente (`06_product_analytics.ipynb`)
* Berechnung der Unit Economics für das Gesamtgeschäft sowie auf Produktebene (`Digital Marketing`, `UI/UX Design`, `Web Developer`) mit proportionaler Zuordnung der Kampagnenausgaben nach Lead-Anteil und Dokumentation von Datengrenzen (fehlende `COGS`-Daten, Abweichungen zwischen `Spend` und `Deals`).
* Modellierung einzelner und kombinierter Wachstumshebel (`UA`, `C1`, `AOV`, `APC`, `CPA/CAC`) und deren Einfluss auf den Deckungsbeitrag (`CM`).
* Formulierung von **HADI-Hypothesen** und **A/B-Testdesigns** mit Stichprobengrößen, Testdauer und Erfolgskriterien.

### 4. Tableau-Dashboard & Präsentation
* **Tableau Public (`Final Project.twbx`):** Interaktive Exploration entlang der vier Bereiche **Overview**, **Managers**, **Calls** und **Advertising** für die Jahre `2023–2024`.
* **Präsentation (`Final Project Anastasiia Dubovyk.pdf`):** Management-taugliche Zusammenfassung auf 13 Folien (Ausgangslage, Datenbereinigung, zentrale Erkenntnisse, Unit Economics je Produkt, Hypothesen und Experimentdesign).

---

## Unit Economics & Wachstumsszenarien

### Gesamtgeschäft (Basismodell)
| UA | B | C1 | AOV | APC | CLTV | LTV | AC | CPA | CAC | CM |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 16.990 | 836 | 4,92 % | 875,25 € | 4,95 | 4.334,58 € | 213,28 € | 149.523,45 € | 8,80 € | 178,86 € | 3.474.185,63 € |

*(Ohne `COGS`, da im Datensatz keine Kostenangaben dazu vorliegen.)*

### Nach Produkt (Basiswerte)
| Produkt | UA | C1 | B | AOV | APC | CLTV | CAC | CPA | CM |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Digital Marketing** | 6.404 | 7,32 % | 469 | 851,04 € | 5,58 | 4.752,39 € | 76,86 € | 5,63 € | 2.192.824 € |
| **UI/UX Design** | 2.025 | 11,16 % | 227 | 953,59 € | 4,71 | 4.490,68 € | 54,61 € | 6,12 € | 1.006.988 € |
| **Web Developer** | 1.542 | 8,75 % | 136 | 828,57 € | 3,13 | 2.595,38 € | 109,43 € | 9,65 € | 338.090 € |

* **Größter Hebel (`C1 +20 %`):** steigert den `CM` in allen drei Produkten um rund **+19,7 % bis +20,3 %** (z. B. Digital Marketing auf `2.638.599 €`, UI/UX Design auf `1.205.476 €`, Web Developer auf `405.570 €`).
* **Weitere Hebel:** `UA +15 %` bringt ca. **+14,7 % bis +15,2 %**, `AOV +10 %` und `APC +10 %` jeweils ca. **+10,1 % bis +10,4 %**, während `CPA & CAC -15 %` nur ca. **+0,2 % bis +0,7 %** bewirkt.

---

## Hypothesen & Experimentdesign

| Test | Thema | Kontrollgruppe (A) / Testgruppe (B) | Stichprobe | Dauer | Erfolgskriterium |
|---|---|---|---:|---:|---|
| **Test 1** | **Traffic-Qualität** | Unverändert / Zusatzbudget in *Organic & Webinar* + Targeting-Anpassung in Problemkampagnen | 1.137 Leads | ~20 Tage | `C1 ≥ 6,42 %`, Buyers FB/Google sinken max. 5 %, Quality `D+E` −10 P.p. |
| **Test 2** | **Anrufstandard** | Bisheriger Ablauf / mind. **5 Anrufe in 3 Tagen** | 85 Leads | ~3 Tage | `Lost` ohne Anrufe −50 %, `C1 ≥ 3,11 %` |
| **Test 3** | **SLA (Reaktionszeit)** | Regulärer Ablauf / Sofort-Benachrichtigung + KPI **≤ 10 Min.** | 1.675 Leads | ~30 Tage | Anteil Antworten `≤ 10 Min. ≥ 50 %`, `Doesn't Answer ≤ 21,7 %` |

---

## Zentrale Erkenntnisse & Handlungsempfehlungen

* **Vertriebsprozess & Anrufe:** Rund `90 %` der Anrufe sind ausgehend, `17 %` bleiben unbeantwortet; `71 %` aller Deals enden als `Lost` (Hauptgrund: `Doesn't Answer`). Ein Standard von mindestens **5 Anrufen in 3 Tagen** und eine Reaktionszeit von **≤ 10 Minuten** adressieren diesen Engpass direkt.
* **Auslastung & Produktfokus:** Die Arbeitslast im Vertriebsteam sollte ausgeglichen werden. **Digital Marketing** liefert das größte Volumen und den höchsten `CM`, **UI/UX Design** weist die beste Conversion (`11,16 %`) und den niedrigsten `CAC` (`54,61 €`) auf, während **Web Developer** bei vergleichbaren Werbekosten den geringsten Deckungsbeitrag erzielt.
* **Zahlungsmodelle:** Rund `86 %` der Käufer zahlen in Raten, nur `14 %` per Einmalzahlung; `11`-Monats-Programme sind etwa `5`-mal häufiger als `6`-Monats-Kurse.
* **Budgetallokation:** Qualitativ hochwertige Kanäle (`Organic`, `Webinar`) gezielt ausbauen, ohne das Volumen aus `Facebook Ads` und `Google Ads` voreilig abzuschneiden.

---

## Kontakt

**Anastasiia Dubovyk**
* LinkedIn: [linkedin.com/in/anastasiiadubovyk](https://www.linkedin.com/in/anastasiiadubovyk/)
* E-Mail: `anastasiia.dubovyk97@gmail.com`
```[cite: 12, 13, 14, 15, 16, 17, 18]
