import os, glob, struct, zlib, re

APP = "./project/app/src/main"
JAVA = f"{APP}/java/ir/nabzbourse/app"

print("===== DIAGNOSTIC: ALL KT FILES =====")
for f in sorted(glob.glob(f"{APP}/java/**/*.kt", recursive=True)):
    print(f)

print("===== DIAGNOSTIC: NETWORK/API FILES =====")
for f in glob.glob(f"{APP}/java/**/*.kt", recursive=True):
    txt = open(f, encoding="utf-8", errors="ignore").read()
    if any(k in txt for k in ["http", "Retrofit", "OkHttp", "URL(", "tsetmc", "bourse", "api"]):
        print(f"--- FILE: {f} ---")
        print(txt[:2500])

def make_png(size, path):
    bg = (10, 14, 39, 255)
    green = (0, 212, 170, 255)
    blue = (74, 158, 255, 255)
    rows = []
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            c = bg
            # رسم نمودار کندلی ساده
            for ratio, col in [(0.28, green), (0.50, blue), (0.72, green)]:
                cx = int(size * ratio)
                w = max(1, int(size * 0.06))
                if abs(x - cx) <= w and int(size * 0.32) <= y <= int(size * 0.72):
                    c = col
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

# ۱. ساخت آیکون‌ها
res = f"{APP}/res"
for d, s in [("mipmap-mdpi", 48), ("mipmap-hdpi", 72), ("mipmap-xhdpi", 96),
             ("mipmap-xxhdpi", 144), ("mipmap-xxxhdpi", 192)]:
    folder = f"{res}/{d}"
    os.makedirs(folder, exist_ok=True)
    make_png(s, f"{folder}/ic_launcher.png")

# اتصال آیکون در AndroidManifest
manifest = f"{APP}/AndroidManifest.xml"
if os.path.exists(manifest):
    m = open(manifest, encoding="utf-8").read()
    m = re.sub(r'android:icon="[^"]*"', 'android:icon="@mipmap/ic_launcher"', m)
    open(manifest, "w", encoding="utf-8").write(m)
    print("Manifest icon updated.")

# ۲. تم سرمه‌ای/آبی تیره (گزینه A)
theme = f"{JAVA}/ui/theme/Theme.kt"
os.makedirs(os.path.dirname(theme), exist_ok=True)
open(theme, "w", encoding="utf-8").write('''package ir.nabzbourse.app.ui.theme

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
print("Theme.kt updated to dark navy.")

# ۳. BiometricHelper.kt
bio = f"{JAVA}/BiometricHelper.kt"
open(bio, "w", encoding="utf-8").write('''package ir.nabzbourse.app

import android.content.Context
import androidx.biometric.BiometricManager
import androidx.biometric.BiometricPrompt
import androidx.biometric.BiometricManager.Authenticators.BIOMETRIC_STRONG
import androidx.core.content.ContextCompat
import androidx.fragment.app.FragmentActivity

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

# ۴. اصلاح MainActivity: ارث‌بری از FragmentActivity + آیکون Home + قفل اثر انگشت
main = f"{JAVA}/MainActivity.kt"
if os.path.exists(main):
    s = open(main, encoding="utf-8").read()
    # تغییر ComponentActivity به FragmentActivity
    s = s.replace("import androidx.activity.ComponentActivity", "import androidx.fragment.app.FragmentActivity")
    s = s.replace("class MainActivity : ComponentActivity()", "class MainActivity : FragmentActivity()")
    # اصلاح آیکون
    s = s.replace("Icons.Default.Menu", "Icons.Default.Home")
    s = s.replace("androidx.compose.material.icons.Icons.Default.Menu", "androidx.compose.material.icons.Icons.Default.Home")
    if "import androidx.compose.material.icons.Icons" not in s:
        s = s.replace("package ir.nabzbourse.app", "package ir.nabzbourse.app\nimport androidx.compose.material.icons.Icons")
    if "import androidx.compose.material.icons.filled.Home" not in s:
        s = s.replace("import androidx.compose.material.icons.Icons", "import androidx.compose.material.icons.Icons\nimport androidx.compose.material.icons.filled.Home")
    # اضافه کردن قفل اثر انگشت با state ساده
    if "var unlocked by remember" not in s:
        s = s.replace("setContent {", '''setContent {
            var unlocked by remember { mutableStateOf(!BiometricHelper.isAvailable(this@MainActivity)) }
            if (!unlocked) {
                LaunchedEffect(Unit) {
                    BiometricHelper.authenticate(
                        activity = this@MainActivity,
                        onSuccess = { unlocked = true },
                        onError = { }
                    )
                }
            }
            if (unlocked) {''')
        # بستن آکولاد اضافه قبل از پایان setContent
        s = s.replace("        }\n    }\n}", "        }\n            }\n        }\n    }\n}")
    open(main, "w", encoding="utf-8").write(s)
    print("MainActivity.kt patched (FragmentActivity + Home + Biometric lock).")

# ۵. اضافه کردن dependencyهای لازم به app/build.gradle.kts
gradle = "./project/app/build.gradle.kts"
if os.path.exists(gradle):
    g = open(gradle, encoding="utf-8").read()
    extra = ""
    if "androidx.biometric" not in g:
        extra += '    implementation("androidx.biometric:biometric:1.1.0")\n'
    if "androidx.fragment:fragment-ktx" not in g:
        extra += '    implementation("androidx.fragment:fragment-ktx:1.8.5")\n'
    if extra:
        g += "\ndependencies {\n" + extra + "}\n"
        open(gradle, "w", encoding="utf-8").write(g)
        print("Gradle dependencies updated.")
