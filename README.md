# 🎮 EpicLow

Bot di notifica automatico che monitora periodicamente le offerte **Historical Low** dei giochi nella tua wishlist Steam e i **giochi gratuiti settimanali** dell'Epic Games Store, inviando avvisi mirati su Telegram.

Il progetto gira interamente nel cloud a **costo zero** tramite GitHub Actions.

---

## 📋 Requisiti

### Requisiti Funzionali
- **RF1 — Lettura Wishlist:** Recupera la lista dei giochi presenti nella wishlist Steam dell'utente tramite le API di IsThereAnyDeal (ITAD).
- **RF2 — Controllo Historical Low:** Verifica se il prezzo attuale di ciascun gioco in wishlist è uguale o inferiore al minimo storico registrato.
- **RF3 — Controllo Epic Games:** Interroga l'endpoint dell'Epic Games Store per individuare i titoli attualmente gratuiti.
- **RF4 — Incrocio Prioritario:** Se un gioco gratuito su Epic è presente nella wishlist Steam, genera una notifica prioritaria evidenziata; in caso contrario, invia una segnalazione standard dei giochi gratis della settimana.
- **RF5 — Notifiche Telegram:** Invia i risultati formattati tramite un Bot Telegram dedicato.

### Requisiti Non Funzionali
- **RNF1 — Costo Zero:** L'intera infrastruttura rientra nei piani gratuiti (GitHub Actions, API ITAD, API Epic, Bot Telegram).
- **RNF2 — Automazione:** Esecuzione autonoma e schedulata nel cloud, senza richiedere un PC o server locale acceso.
- **RNF3 — Sicurezza:** Nessuna credenziale o API key salvata in chiaro nel repository (gestione esclusiva tramite GitHub Secrets).
- **RNF4 — Idempotenza (Anti-Spam):** Evita notifiche duplicate per offerte già segnalate nei giorni precedenti.

### Out of Scope (v1.0)
- Interfaccia web o applicazione mobile dedicata.
- Supporto multi-utente (progettato per un singolo account personale).
- Comandi interattivi sul bot Telegram (comunicazione unidirezionale: solo invio notifiche).

---

## 🏗️ Architettura

Il sistema è composto da uno script Python stateless (con stato opzionale salvato su file JSON nella v1.1) eseguito periodicamente da GitHub Actions.

```text
[GitHub Actions (Cron)]
         │
         ▼
   [main.py (Python)]
     ├──▶ API IsThereAnyDeal (Wishlist Steam + Historical Low)
     ├──▶ API Epic Games Store (Giochi gratis della settimana)
     │
     ▼ (Incrocio dati & filtraggio)
[Telegram Bot API] ──▶ 📱 Notifica sullo smartphone
```

### Stack Tecnologico
- **Linguaggio:** Python 3.12+
- **Scheduling & Hosting:** GitHub Actions (`cron`)
- **Dati Prezzi & Wishlist:** [IsThereAnyDeal API](https://docs.isthereanydeal.com/)
- **Dati Giochi Gratis:** Epic Games Store Backend JSON
- **Canale di Notifica:** Telegram Bot API (`sendMessage`)

---

## 🗺️ Roadmap

| Versione | Milestone | Funzionalità implementate | Stato |
| :--- | :--- | :--- | :--- |
| **v0.1** | *Proof of Concept* | Script Python locale che interroga l'API di Epic Games e stampa i giochi gratis nel terminale. | ⬜ Da fare |
| **v0.2** | *Notifiche Telegram* | Integrazione del Bot Telegram per inviare l'elenco dei giochi gratis su smartphone. | ⬜ Da fare |
| **v0.3** | *Steam & Historical Low* | Integrazione API IsThereAnyDeal per controllo minimi storici e incrocio con Epic Games. | ⬜ Da fare |
| **v1.0** | **MVP in Produzione** | Configurazione workflow GitHub Actions con esecuzione giornaliera e GitHub Secrets. | ⬜ Da fare |
| **v1.1** | *Anti-Spam (Stato)* | Salvataggio di un file `notified.json` nel repo per tracciare le offerte già inviate ed evitare doppioni. | ⬜ Da fare |

### 💡 Idee Future (Backlog v2.0+)
- Soglie di prezzo personalizzate per singolo gioco (es. avvisami solo sotto i 15€).
- Supporto ad altri store (GOG, Humble Bundle, Prime Gaming).
- Comandi interattivi su Telegram (es. `/check` per forzare un controllo manuale).
- Supporto a notifiche alternative tramite Discord Webhook.

---

## ⚙️ Configurazione (Setup)

1. **Clona il repository** (o creane uno privato da questo template).
2. **Configura i GitHub Secrets** in `Settings` → `Secrets and variables` → `Actions`:
   - `TELEGRAM_TOKEN`: Il token del bot ottenuto da `@BotFather`.
   - `TELEGRAM_CHAT_ID`: Il tuo Chat ID Telegram.
   - `ITAD_API_KEY`: La tua chiave API di IsThereAnyDeal.
3. **Attiva GitHub Actions:** Vai nella scheda `Actions` del repository e avvia il workflow manualmente (`workflow_dispatch`) per verificare che tutto funzioni.

---

## 📂 Struttura del Progetto

```text
.
├── .github/
│   └── workflows/
│       └── check_games.yml   # Configurazione cron di GitHub Actions
├── main.py                   # Script principale
├── requirements.txt          # Dipendenze Python
├── notified.json             # (v1.1) Storico delle offerte già notificate
└── README.md
```
