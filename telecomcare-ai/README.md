# TelecomCare AI
Bilingual telecom support academic prototype for a hypothetical operator.

## Stack
- Web: React + Vite
- Mobile: Expo React Native starter
- Backend: Python FastAPI
- AI: OpenAI Responses API (optional; FAQ fallback works without key)
- Data: Firebase Firestore via Admin SDK (optional; demo in-memory mode otherwise)

## Run backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

## Run web
```bash
cd web
npm install
cp .env.example .env
npm run dev
```
Open http://localhost:5173.

## Run mobile
```bash
cd mobile
npm install
cp .env.example .env
# Set EXPO_PUBLIC_API_URL to your computer LAN IP, e.g. http://192.168.1.10:8000
npx expo start
```
Use Expo Go to scan QR. Android emulator: use http://10.0.2.2:8000.

## Configuration
Set OPENAI_API_KEY in backend/.env. Never expose it in frontend/mobile.
For Firestore set FIREBASE_PROJECT_ID and either FIREBASE_SERVICE_ACCOUNT_JSON or FIREBASE_SERVICE_ACCOUNT_PATH.
Without credentials, the sample customer CUST-1001 and sample tickets use in-memory demo storage.

## Important
This is independent academic software, not Airtel software. Network status, billing, plans, usage and customer profile are simulated. Actual carrier diagnostics, billing and CRM require operator-approved APIs, credentials and security review. Replace the demo customer header with verified Firebase Authentication ID-token validation before production.
