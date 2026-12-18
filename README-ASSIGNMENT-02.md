# Group 04 website — Assignment 02 integration

Assignment 02 now embeds the TelecomCare AI React + Vite application in an iframe.
The Group 04 navigation and Assignments 01 and 03 are preserved.

## 1. Build the React app (first time, and after app changes)

Open Terminal and run:

```bash
cd group04-site/telecomcare-app
npm install
cp .env.example .env
npm run build
```

The build creates `telecomcare-app/dist/`. Assignment 02 loads that built page.

## 2. Run the Group 04 website locally

Open a second Terminal window:

```bash
cd group04-site
python3 -m http.server 5500
```

Open http://localhost:5500/ and select **Assignment 02**.

Do not open `index.html` by double-clicking it; use the local web server.

## 3. Start the TelecomCare API

The React dashboard calls the FastAPI backend at `http://localhost:8000` by default.
Start your current TelecomCare backend separately and make sure it exposes the
`/api/dashboard`, `/api/billing`, `/api/usage`, `/api/tickets`, `/api/chat`, and
`/api/escalate` endpoints.

If your backend is hosted elsewhere, change `VITE_API_URL` in
`telecomcare-app/.env` to that API's base URL, then rebuild with `npm run build`.

The backend must allow the website's origin in its CORS settings. For local
testing, that origin is `http://localhost:5500`.

## 4. Deployment

Upload the whole `group04-site` folder, including the generated
`telecomcare-app/dist/` directory, to your static host. The FastAPI backend
must also be deployed separately; a static HTML host cannot run the Python API.

Never put Gemini/OpenAI API keys in the React `.env` file. AI provider keys
belong only in the backend environment.
