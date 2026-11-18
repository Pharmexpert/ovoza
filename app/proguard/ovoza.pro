# Ovoza 10.0 — R8 qoidalari (build_all.sh: --pg-conf proguard/ovoza.pro + AAR/JAR ichidagi proguard.txt lar)
-keepattributes *Annotation*,Signature,InnerClasses,EnclosingMethod,Exceptions,SourceFile,LineNumberTable
-renamesourcefileattribute SourceFile

# Ilova kodi: JavascriptInterface (WebView koʻprigi), JNA/JNI orqali chaqiriladigan sinflar, Reminder/Widget (manifestdagi komponentlar)
-keep class uz.ovozxat.** { *; }
-keepclassmembers class * { @android.webkit.JavascriptInterface <methods>; }

# Nutqni tanish: Vosk (JNA orqali libvosk.so — metod nomlari oʻzgarmasligi shart)
-keep class org.vosk.** { *; }
-keep class com.sun.jna.** { *; }
-keepclassmembers class * extends com.sun.jna.** { *; }
-keep interface * extends com.sun.jna.Library { *; }

# ONNX Runtime (JNI)
-keep class ai.onnxruntime.** { *; }

# Tesseract4Android (JNI)
-keep class com.googlecode.tesseract.android.** { *; }
-keep class com.googlecode.leptonica.android.** { *; }

# MP3 kodlash (jump3r)
-keep class de.sciss.jump3r.** { *; }

# AndroidManifest.xml da nomi bilan koʻrsatilgan komponentlar (R8 manifestni oʻqimaydi — qoʻlda saqlanadi)
-keep class androidx.core.app.CoreComponentFactory { *; }
-keep class com.google.android.datatransport.** { *; }
-keep class * extends android.app.Activity
-keep class * extends android.app.Service
-keep class * extends android.content.BroadcastReceiver
-keep class * extends android.content.ContentProvider
-keep class * extends android.app.Application

# Google Play Billing, Play services, Credentials/Google ID (refleksiya va manifestdagi komponentlar)
-keep class com.android.billingclient.** { *; }
-keep class com.google.android.gms.** { *; }
-keep class androidx.credentials.** { *; }
-keep class com.google.android.libraries.identity.googleid.** { *; }
-keep class androidx.webkit.** { *; }

# Kotlin (credentials/googleid Kotlin'da yozilgan) — kerakli metadata
-keep class kotlin.Metadata { *; }
-keepclassmembers class kotlin.** { *; }
-dontwarn kotlin.**
-dontwarn kotlinx.**
-dontwarn org.jetbrains.annotations.**
-dontwarn org.checkerframework.**
-dontwarn com.google.**
-dontwarn androidx.**
-dontwarn javax.**
-dontwarn java.**
-dontwarn sun.**
-dontwarn org.vosk.**
-dontwarn com.sun.jna.**
-dontwarn ai.onnxruntime.**
-dontwarn de.sciss.**
-dontwarn org.json.**
-dontnote **
-ignorewarnings
# 11.8: Play Asset Delivery — Play doʻkoni xizmat nomlari orqali chaqiradi
-keep class com.google.android.play.core.assetpacks.** { *; }
-keep class com.google.android.play.core.common.** { *; }
-dontwarn com.google.android.play.core.**
