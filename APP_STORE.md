# Putting Gym Logging on the App Store

The web app keeps working at the GitHub Pages link. This builds the same app as a real iPhone app.

## What you need (one time)
1. **A Mac** with **Xcode** (free, Mac App Store).
2. **Apple Developer Program**: $99/year at developer.apple.com/programs. Enroll as an individual now; switch to a company (LLC) later if you form one.
3. **Node.js 20+** from nodejs.org.

## Build it (about 20 minutes the first time)
```
git clone https://github.com/kalayoub08-sketch/Logbook.git
cd Logbook
npm install
npm run build
npx cap add ios
npm run ios          # opens Xcode
```
In Xcode: click **App** in the left list → **Signing & Capabilities** → pick your Team (your Apple Developer account). Plug in your iPhone, pick it at the top, press ▶︎. The app installs on your phone.

## Before submitting
- **Bundle ID** is `com.gymlogging.app` in `capacitor.config.json`. Change it now if you pick a new app name; it can never change after the first upload.
- **Google sign-in**: in Firebase console → Project settings → Add app → iOS, use the same bundle ID, download `GoogleService-Info.plist`, drag it into Xcode under App/App. The native Google sign-in plugin is already listed in package.json; Claude wires the code once the iOS app exists.
- **Steps (Apple Health)**: in Xcode → Signing & Capabilities → **+ Capability → HealthKit**. The `capacitor-health` plugin is listed; Claude wires step sync once this is on.
- **App Store listing** (App Store Connect): name, subtitle, 6.7" screenshots, description, keywords, support URL, privacy policy URL: `https://kalayoub08-sketch.github.io/Logbook/privacy.html`.
- **App Privacy form**: data linked to the user: email, fitness, health (body weight), photos, user content. Not used for tracking.
- **Account deletion**: already in Settings → Delete my account (Apple requires it).

## Upload
Xcode → Product → **Archive** → Distribute App → App Store Connect. Then in App Store Connect add it to **TestFlight** (beta testers get it with one link, no review wait for internal testers) or submit for review (usually 1 to 3 days).

## Android (optional)
Install Android Studio, then `npx cap add android` and `npm run android`. Google Play costs $25 once.
