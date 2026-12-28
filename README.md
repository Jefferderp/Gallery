# Gallery • Auto Refresh

Unofficial fork of [Fossify Gallery](https://github.com/FossifyOrg/Gallery/releases). [Download the signed universal FOSS APK](https://github.com/Jefferderp/Gallery/releases/latest).

[GitHub Actions](https://github.com/Jefferderp/Gallery/actions/workflows/release.yml) checks for stable upstream releases daily at 06:23 UTC, oldest new version first (one per run). It merges the release tag, keeps the fork's `.github` and README, builds and signs the universal APK, and tests refresh on an emulator before pushing the merge and publishing `X.Y.Z-refresh.1` with `SHA256SUMS`. Conflicts outside those paths or failed checks stop publication. After resolving a conflict on `auto-refresh`, run the workflow with a blank tag to retry. Use **Verify only** to test without publishing or enter the next `X.Y.Z-refresh.N` tag for a fork-only update.

Every 30 days, the first daily check with no pending release downloads the latest published APK, checks `SHA256SUMS`, and verifies the APK signature against the fork's pinned certificate. Only a successful check updates the [integrity report](.github/release-audit.md). Failures retry on the next eligible run. No signing key or external scheduler is needed for the audit.

On launch and when returning from the background, the first visible folder or media grid runs the same refresh as a downward swipe. Opening another Gallery screen does not count as leaving the app. Permission and folder authentication checks still apply. If you return to the photo viewer, the grid refreshes when you go back to it.

This fork keeps `org.fossify.gallery` and uses its own signing key. Back up settings and any app-private media, including items you need from the recycle bin, before uninstalling another build. The store links below are for the upstream app, not this fork.

## Fossify Gallery (upstream)

<img alt="Logo" src="graphics/icon.webp" width="120" />

<a href='https://play.google.com/store/apps/details?id=org.fossify.gallery'><img alt='Get it on Google Play' src='https://play.google.com/intl/en_us/badges/static/images/badges/en_badge_web_generic.png' height=80/></a> <a href="https://f-droid.org/en/packages/org.fossify.gallery/"><img src="https://fdroid.gitlab.io/artwork/badge/get-it-on-en.svg" alt="Get it on F-Droid" height=80/></a> <a href="https://apt.izzysoft.de/fdroid/index/apk/org.fossify.gallery"><img src="https://gitlab.com/IzzyOnDroid/repo/-/raw/master/assets/IzzyOnDroid.png" alt="Get it on IzzyOnDroid" height=80/></a>

Unleash memories, not personal data. Fossify Gallery is the ultimate photo and video app that's as powerful as it is private. No ads, no unnecessary permissions – just a seamless experience tailored for you.

**🖼️ PHOTO EDITING AT YOUR FINGERTIPS:**  
Enhance your photos with our basic yet powerful photo editor. Crop, resize, rotate, flip, draw, and apply stunning filters, all without compromising your privacy. Take control of your memories like never before.

**🌐 PRIVACY FIRST, ALWAYS:**  
Your privacy matters. Ditch the data-hungry giants. Fossify Gallery puts you in control. Strip away EXIF metadata like GPS coordinates and camera details, keeping your memories yours, and yours alone.

**🔒 SUPERIOR SECURITY:**  
Lock down your memories with pin, pattern, or fingerprint protection. Secure specific photos, videos, or the entire app – you decide who gets access. Peace of mind, guaranteed.

**🔄 RECOVER WITH EASE:**  
Breathe easy, accidents happen! Fossify Gallery's built-in recycle bin lets you recover deleted photos and videos in seconds. No more lost treasures, just pure relief.

**🎨 YOUR GALLERY, YOUR STYLE:**  
Customize the look, feel, and functionality to match your style. From UI themes to function buttons, Fossify Gallery gives you the creative freedom you crave.

**📷 UNIVERSAL FORMAT FREEDOM:**  
JPEG, JPEG XL, PNG, MP4, MKV, RAW, SVG, GIF, AVIF, videos, and more – we've got your memories covered, in any format you choose. No restrictions, just limitless possibilities.

**✨ MATERIAL DESIGN WITH DYNAMIC THEMES:**  
Experience the beauty of intuitive material design with dynamic themes. Want more? Dive into custom themes and make your gallery truly unique.

➡️ Explore more Fossify apps: https://www.fossify.org<br>
➡️ Open-Source Code: https://www.github.com/FossifyOrg<br>
➡️ Join the community on Reddit: https://www.reddit.com/r/Fossify<br>
➡️ Connect on Telegram: https://t.me/Fossify

<div align="center">
<img alt="App image" src="fastlane/metadata/android/en-US/images/phoneScreenshots/1_en-US.png" width="30%">
<img alt="App image" src="fastlane/metadata/android/en-US/images/phoneScreenshots/2_en-US.png" width="30%">
<img alt="App image" src="fastlane/metadata/android/en-US/images/phoneScreenshots/3_en-US.png" width="30%">
</div>
