import os, re, glob

BASE = "./project"
APP = f"{BASE}/app/src/main"

# ---------- ۱. گزارش تشخیصی ----------
print("===== DIAGNOSTIC: .kt files =====")
for f in sorted(glob.glob(f"{APP}/java/**/*.kt", recursive=True)):
    print(f)

print("===== DIAGNOSTIC: ApiService / Repository / Network contents =====")
for name in ["ApiService.kt", "Repository.kt", "Network.kt", "MarketApi.kt", "StockApi.kt"]:
    for f in glob.glob(f"{APP}/java/**/{name}", recursive=True):
        print(f"----- {f} -----")
        print(open(f, encoding="utf-8").read()[:3000])

# ---------- ۲. تم سرمه‌ای حرفه‌ای (گزینه A) ----------
theme_path = f"{APP}/java/ir/nabzbourse/app/ui/theme/Theme.kt"
if os.path.exists(theme_path):
    open(theme_path, "w", encoding="utf-8").write('''package ir.nabzbourse.app.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val Light = lightColorScheme(
    primary = Color(0xFF0B6E4F),
    onPrimary = Color.White,
    secondary = Color(0xFFB8860B),
    background = Color(0xFFF7F7F9),
    surface = Color.White
)

private val Dark = darkColorScheme(
    primary = Color(0xFF00D4AA),
    onPrimary = Color(0xFF0A0E27),
    secondary = Color(0xFF4A9EFF),
    background = Color(0xFF0A0E27),
    surface = Color(0xFF1A1F3A),
    onBackground = Color(0xFFE0E0E0),
    onSurface = Color(0xFFE0E0E0)
)

@Composable
fun NabzBourseTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = if (isSystemInDarkTheme()) Dark else Light,
        content = content
    )
}
''')
    print("Theme.kt updated (Option A dark navy).")

# ---------- ۳. آیکون اختصاصی (نمودار کندلی) ----------
import struct, zlib
def make_png(size, path):
    # PNG ساده: پس‌زمینه سرمه‌ای + سه شمع سبز/آبی
    rows = []
    bg = (10, 14, 39, 255)
    green = (0, 212, 170, 255)
    blue = (74, 158, 255, 255)
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            c = bg
            # سه شمع در وسط
            cx = size * (0.28 + 0.22 * (x > size * 0.35) + 0.22 * (x > size * 0.62))
            if abs(x - cx) < size * 0.05 and size * 0.3 < y < size * 0.75:
                c = green if x < size * 0.5 else blue
            row += bytes(c)
        rows.append(bytes(row))
    raw = b"".join(rows)
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    open(path, "wb").write(png)

res = f"{APP}/res"
for d, s in [("mipmap-mdpi", 48), ("mipmap-hdpi", 72), ("mipmap-xhdpi", 96),
             ("mipmap-xxhdpi", 144), ("mipmap-xxxhdpi", 192)]:
    p = f"{res}/{d}"
    os.makedirs(p, exist_ok=True)
    make_png(s, f"{p}/ic_launcher.png")
print("Icon PNGs created in mipmap folders.")

# ---------- ۴. اصلاح AndroidManifest برای آیکون ----------
man = f"{APP}/AndroidManifest.xml"
s = open(man, encoding="utf-8").read()
s = s.replace('android:icon="@android:drawable/ic_menu_info_details"',
              'android:icon="@mipmap/ic_launcher"')
open(man, "w", encoding="utf-8").write(s)
print("AndroidManifest icon updated.")

# ---------- ۵. BiometricHelper.kt (اثر انگشت برای قفل ورود) ----------
bio_path = f"{APP}/java/ir/nabzbourse/app/BiometricHelper.kt"
open(bio_path, "w", encoding="utf-8").write('''package ir.nabzbourse.app

import android.content.Context
import androidx.biometric.BiometricManager
import androidx.biometric.BiometricPrompt
import androidx.core.content.ContextCompat
import androidx.fragment.app.FragmentActivity
import androidx.biometric.BiometricManager.Authenticators.BIOMETRIC_STRONG

object BiometricHelper {
    fun isAvailable(context: Context): Boolean {
        val manager = BiometricManager.from(context)
        return manager.canAuthenticate(BIOMETRIC_STRONG) == BiometricManager.BIOMETRIC_SUCCESS
    }

    fun authenticate(
        activity: FragmentActivity,
        onSuccess: () -> Unit,
        onError: (String) -> Unit
    ) {
        val executor = ContextCompat.getMainExecutor(activity)
        val prompt = BiometricPrompt(activity, executor,
            object : BiometricPrompt.AuthenticationCallback() {
                override fun onAuthenticationSucceeded(result: BiometricPrompt.AuthenticationResult) {
                    onSuccess()
                }
                override fun onAuthenticationError(errorCode: Int, errString: CharSequence) {
                    onError(errString.toString())
                }
            })
        val info = BiometricPrompt.PromptInfo.Builder()
            .setTitle("نبض بورس")
            .setSubtitle("برای ورود، اثر انگشت را لمس کنید")
            .setNegativeButtonText("انصراف")
            .setAllowedAuthenticators(BIOMETRIC_STRONG)
            .build()
        prompt.authenticate(info)
    }
}
''')
print("BiometricHelper.kt created.")
