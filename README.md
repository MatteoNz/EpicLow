# 🎮 EpicLow

![Status](https://img.shields.io/badge/milestone-v0.1%20Proof%20of%20Concept-blue)
![Python](https://img.shields.io/badge/python-3.12%2B-3776AB?logo=python&logoColor=white)
![Hosting](https://img.shields.io/badge/hosting-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)
![Cost](https://img.shields.io/badge/cost-zero--cost-success)

Automated serverless notification bot that periodically monitors **Historical Low** deals for games on a Steam wishlist and **weekly free games** on the Epic Games Store, sending targeted alerts via Telegram.

Designed to run entirely in the cloud at **zero cost** through GitHub Actions.

---

## 📋 Requirements & Scope

### Functional Requirements
- **FR1 — Wishlist Sync:** Fetch the user's Steam wishlist via the [IsThereAnyDeal (ITAD) API](https://docs.isthereanydeal.com/).
- **FR2 — Historical Low Detection:** Check whether the current best price of each wishlisted game matches or beats its all-time historical low.
- **FR3 — Epic Games Freebies Check:** Query the Epic Games Store catalog backend to identify currently active free promotions.
- **FR4 — Priority Cross-Match:** Highlight an alert with high priority whenever an Epic Games freebie is also on the user's Steam wishlist; otherwise send a standard weekly free-games summary.
- **FR5 — Telegram Notifications:** Deliver formatted deal summaries through a dedicated Telegram Bot.

### Non-Functional Requirements
- **NFR1 — Zero Cost:** Entirely powered by free-tier services (GitHub Actions, ITAD API, Epic Games public catalog endpoint, Telegram Bot API).
- **NFR2 — Serverless Automation:** Scheduled cloud execution without requiring a local machine or dedicated VPS.
- **NFR3 — Secret Security:** No credentials or API keys hardcoded or committed to version control (managed via local `.env` in development and GitHub Secrets in production).
- **NFR4 — Idempotency (Anti-Spam):** Prevent duplicate notifications for deals that were already reported on previous runs.

### Out of Scope (`v1.0`)
- Dedicated web dashboard or mobile app.
- Multi-user account management (built for personal single-user usage).
- Two-way interactive Telegram bot commands (one-way push notifications only).

---

## 🏗️ Architecture

EpicLow is a lightweight, stateless Python script (with optional JSON state persistence introduced in `v1.1`) scheduled to run daily via GitHub Actions.

```mermaid
flowchart TD
    GHA["GitHub Actions (Daily Cron)"] --> MAIN["main.py (Python 3.12+)"]
    MAIN --> ITAD["IsThereAnyDeal API (Steam Wishlist & Historical Lows)"]
    MAIN --> EPIC["Epic Games Store Backend (Weekly Free Games)"]
    ITAD --> FILTER["Cross-Match & Anti-Spam Filter"]
    EPIC --> FILTER
    FILTER --> TG["Telegram Bot API (Smartphone Notification)"]
```

### Tech Stack
- **Language:** Python 3.12+
- **HTTP Client:** `requests`
- **Scheduling & Compute:** GitHub Actions (`cron` + `workflow_dispatch`)
- **Price & Wishlist Data:** [IsThereAnyDeal API](https://docs.isthereanydeal.com/)
- **Free Games Data:** Epic Games Store `freeGamesPromotions` JSON endpoint
- **Notification Channel:** Telegram Bot API (`sendMessage`)

---

## 🗺️ Roadmap

| Version | Milestone | Scope & Features | Status |
| :--- | :--- | :--- | :--- |
| **v0.1** | *Proof of Concept* | Local Python script querying the Epic Games Store endpoint and printing currently active free games to the terminal. | ✅ Done |
| **v0.2** | *Telegram Notifications* | Telegram Bot integration to deliver the active Epic free-games list to a smartphone. | ⬜ Planned |
| **v0.3** | *Steam & Historical Lows* | IsThereAnyDeal API integration for Steam wishlist historical lows and cross-matching with Epic freebies. | ⬜ Planned |
| **v1.0** | **Production MVP** | Automated daily GitHub Actions workflow wired to GitHub Secrets. | ⬜ Planned |
| **v1.1** | *Anti-Spam State* | Persist a `notified.json` state file in the repository to avoid sending duplicate alerts across daily runs. | ⬜ Planned |

### 💡 Future Ideas (`v2.0+` Backlog)
- Custom per-game price thresholds (e.g., notify only when a title drops below €15).
- Additional storefronts & bundles (GOG, Humble Bundle, Prime Gaming).
- Interactive Telegram commands (e.g., `/check` to trigger an on-demand scan).
- Optional Discord Webhook notification channel.

---

## 🚀 Getting Started

### Run Locally (`v0.1` — Available Now)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/MatteoNz/EpicLow.git
   cd EpicLow
   ```

2. **Create and activate a virtual environment:**
   ```bash
   # Windows (PowerShell)
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

   # Linux / macOS
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies and run:**
   ```bash
   pip install -r requirements.txt
   python main.py
   ```

   **Example output:**
   ```text
   Controllo giochi gratuiti su Epic Games Store...

   Trovato 1 gioco gratuito attivo:

   1. My Time at Sandrock
      Gratis fino al   : 18/12/2026 17:00
      Link             : https://store.epicgames.com/it/p/my-time-at-sandrock
   ```

### Cloud & Environment Configuration (`v0.2` – `v1.0`)

- **Local environment (`v0.2+`):** Copy `.env.example` to `.env` and populate your credentials:
  - `TELEGRAM_TOKEN` — Bot token issued by `@BotFather`.
  - `TELEGRAM_CHAT_ID` — Target Telegram user/chat ID.
  - `ITAD_API_KEY` — API key from IsThereAnyDeal (`v0.3+`).
- **GitHub Actions (`v1.0`):** Add the same three keys under `Settings` → `Secrets and variables` → `Actions`, then enable and test the workflow from the **Actions** tab via `workflow_dispatch`.

---

## 📂 Project Structure

```text
.
├── .github/
│   └── workflows/
│       └── check_games.yml   # (Planned: v1.0) Daily GitHub Actions cron workflow
├── .env.example              # Template for local environment variables
├── .gitignore                # Python & environment ignore rules
├── main.py                   # Main entry point (currently implements Epic Games freebies check)
├── notified.json             # (Planned: v1.1) State file tracking already-notified deals
├── requirements.txt          # Python dependencies
└── README.md
```
