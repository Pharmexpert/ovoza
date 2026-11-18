# Ovoza — Google Play production access application (draft)

Status: draft prepared 2026-10-18. Submit only after ≥12 testers have been opted in for ≥14 consecutive days (earliest ≈ 2026-11-01). Update the numbers in [brackets] from Play Console → Closed testing → Testers / Statistics before submitting.

## Part 1. About your closed test

**How did you recruit users for your closed test?**
Testers were recruited personally by the developer from colleagues, students and acquaintances in Uzbekistan who match the app's audience: Uzbek speakers who read books and documents, learn English or Russian, and dictate notes in Uzbek, Russian or English. Each tester received written instructions (how to join, what to test, how to send feedback) and a list of weekly tasks.

**How easy was it to recruit testers?** Easy / Neither easy nor difficult.

**Describe the engagement you received from testers during your closed test.**
[N] testers stayed opted in for the full 14+ days. Testers used the main features daily: reading PDF/EPUB books with text-to-speech (including the offline Uzbek voice, downloaded on demand), voice dictation in Uzbek/Russian/English, PDF annotation, the vocabulary trainer and the notebook. Feedback was collected through the in-app "Help & feedback" form (with optional diagnostics), Play's private feedback and email (texnopharm@gmail.com). We received [N] reports: [N] bugs, [N] suggestions, [N] questions.

**Summarise the feedback and how you collected it.**
Main themes: [e.g. offline Uzbek voice download speed on slow networks; text-to-speech pronunciation of abbreviations; PDF annotation on small screens; dictation punctuation]. Feedback was collected via the in-app support form (stored on our server, visible in the admin panel), crash reports sent by users with consent, and Play Console pre-launch / Android vitals data.

## Part 2. About your app or game

**Who is the intended audience?**
Teenagers (13+) and adults in Uzbekistan and Uzbek-speaking communities: students, teachers, professionals and readers who want to listen to books and documents in Uzbek, dictate text in three languages and learn vocabulary (English/Russian/Uzbek, A1–C2, IELTS).

**Describe how your app provides value to users.**
Ovoza is one of very few apps with a natural-sounding Uzbek text-to-speech voice that works fully offline. It lets users listen to any PDF, EPUB, DOCX or TXT book with sentence highlighting, turn books into MP3 audiobooks, dictate notes by voice, annotate PDFs and study 15,000+ words with spaced repetition. All core features are free, there are no ads, and personal content stays on the device.

**How many installs do you expect in your first year?** 10,000 – 50,000 (adjust).

## Part 3. Production readiness

**What changes did you make based on the closed test?**
[List per build, e.g.]
- 10.1.2 (141): in-app account deletion (Settings → Account → Delete account) with server-side deletion; deletion page https://ovoza.cloud/delete-account.
- [10.1.x]: fixes based on tester reports — [describe].

**How did you decide your app is ready for production?**
No open critical bugs from testers for [N] days; crash-free users ≥ [99.x]% and ANR rate ≤ [0.x]% in Android vitals; all policy declarations completed (Data safety, content rating, target audience 13+, foreground-service media playback with demo video, reviewer access code); automated UI test suite (28 suites) and server tests pass before every release.

## Reference links
- Privacy policy: https://ovoza.cloud/privacy
- Account deletion: https://ovoza.cloud/delete-account
- Foreground service demo: https://ovoza.cloud/demo/fgs-media-playback.mp4
- Tester opt-in (web): https://play.google.com/apps/testing/uz.ovoza
