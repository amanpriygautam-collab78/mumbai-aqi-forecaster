# Mobile app source files

Latest versions of the Expo app's source files (the full app lives in ~/projects/mumbai-air-app).
Update the app with:

    cd ~/projects/mumbai-air-app
    R=https://raw.githubusercontent.com/amanpriygautam-collab78/mumbai-aqi-forecaster/main/mobile/src
    curl -fsSL $R/app/index.tsx -o src/app/index.tsx
    curl -fsSL $R/GodecLogo.tsx -o src/GodecLogo.tsx
    curl -fsSL $R/i18n.ts      -o src/i18n.ts
    curl -fsSL $R/config.ts    -o src/config.ts
