import os, glob, re, struct, zlib

APP = "./project/app/src/main"
JAVA = APP + "/java/ir/nabzbourse/app"
RES = APP + "/res"

# 1. Icon
def make_png(size, path):
    bg = (10, 14, 39, 255)
    green = (0, 212, 170, 255)
    blue = (74, 158, 255, 255)
    rows = []
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            c = bg
            for ratio, col in [(0.28, green), (0.5, blue), (0.72, green)]:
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

for d, s in [("mipmap-mdpi", 48), ("mipmap-hdpi", 72), ("mipmap-xhdpi", 96), ("mipmap-xxhdpi", 144), ("mipmap-xxxhdpi", 192)]:
    folder = RES + "/" + d
    os.makedirs(folder, exist_ok=True)
    make_png(s, folder + "/ic_launcher.png")

for old in ["ic_launcher_round.png", "ic_launcher_foreground.png"]:
    for f in glob.glob(RES + "/**/" + old, recursive=True):
        try:
            os.remove(f)
        except Exception:
            pass

manifest = APP + "/AndroidManifest.xml"
if os.path.exists(manifest):
    m = open(manifest, encoding="utf-8").read()
    m = re.sub(r'android:icon="[^"]*"', 'android:icon="@mipmap/ic_launcher"', m)
    m = re.sub(r'android:roundIcon="[^"]*"', 'android:roundIcon="@mipmap/ic_launcher"', m)
    open(manifest, "w", encoding="utf-8").write(m)

# 2. Theme (forced dark navy)
theme = JAVA + "/ui/theme/Theme.kt"
os.makedirs(os.path.dirname(theme), exist_ok=True)
theme_code = "package ir.nabzbourse.app.ui.theme\n\n"
theme_code += "import androidx.compose.material3.MaterialTheme\n"
theme_code += "import androidx.compose.material3.darkColorScheme\n"
theme_code += "import androidx.compose.runtime.Composable\n"
theme_code += "import androidx.compose.ui.graphics.Color\n\n"
theme_code += "private val Dark = darkColorScheme(\n"
theme_code += "    primary = Color(0xFF00D4AA),\n"
theme_code += "    onPrimary = Color(0xFF0A0E27),\n"
theme_code += "    secondary = Color(0xFF4A9EFF),\n"
theme_code += "    onSecondary = Color(0xFF0A0E27),\n"
theme_code += "    background = Color(0xFF0A0E27),\n"
theme_code += "    onBackground = Color(0xFFE0E0E0),\n"
theme_code += "    surface = Color(0xFF1A1F3A),\n"
theme_code += "    onSurface = Color(0xFFE0E0E0),\n"
theme_code += "    surfaceVariant = Color(0xFF141A33),\n"
theme_code += "    onSurfaceVariant = Color(0xFFB0B8D0),\n"
theme_code += "    outline = Color(0xFF2A3352)\n"
theme_code += ")\n\n"
theme_code += "@Composable\n"
theme_code += "fun NabzBourseTheme(content: @Composable () -> Unit) {\n"
theme_code += "    MaterialTheme(colorScheme = Dark, content = content)\n"
theme_code += "}\n"
open(theme, "w", encoding="utf-8").write(theme_code)

# 3. BiometricHelper
bio = JAVA + "/BiometricHelper.kt"
bio_code = "package ir.nabzbourse.app\n\n"
bio_code += "import android.content.Context\n"
bio_code += "import androidx.biometric.BiometricManager\n"
bio_code += "import androidx.biometric.BiometricPrompt\n"
bio_code += "import androidx.biometric.BiometricManager.Authenticators.BIOMETRIC_STRONG\n"
bio_code += "import androidx.core.content.ContextCompat\n"
bio_code += "import androidx.fragment.app.FragmentActivity\n\n"
bio_code += "object BiometricHelper {\n"
bio_code += "    fun isAvailable(context: Context): Boolean {\n"
bio_code += "        val manager = BiometricManager.from(context)\n"
bio_code += "        return manager.canAuthenticate(BIOMETRIC_STRONG) == BiometricManager.BIOMETRIC_SUCCESS\n"
bio_code += "    }\n"
bio_code += "    fun authenticate(activity: FragmentActivity, onSuccess: () -> Unit, onError: (String) -> Unit) {\n"
bio_code += "        val executor = ContextCompat.getMainExecutor(activity)\n"
bio_code += "        val prompt = BiometricPrompt(activity, executor, object : BiometricPrompt.AuthenticationCallback() {\n"
bio_code += "            override fun onAuthenticationSucceeded(result: BiometricPrompt.AuthenticationResult) { onSuccess() }\n"
bio_code += "            override fun onAuthenticationError(errorCode: Int, errString: CharSequence) { onError(errString.toString()) }\n"
bio_code += "        })\n"
bio_code += "        val info = BiometricPrompt.PromptInfo.Builder()\n"
bio_code += "            .setTitle(\"نبض بورس\")\n"
bio_code += "            .setSubtitle(\"برای ورود، اثر انگشت را لمس کنید\")\n"
bio_code += "            .setNegativeButtonText(\"انصراف\")\n"
bio_code += "            .setAllowedAuthenticators(BIOMETRIC_STRONG)\n"
bio_code += "            .build()\n"
bio_code += "        prompt.authenticate(info)\n"
bio_code += "    }\n"
bio_code += "}\n"
open(bio, "w", encoding="utf-8").write(bio_code)

# 4. MainActivity
main = JAVA + "/MainActivity.kt"
if os.path.exists(main):
    s = open(main, encoding="utf-8").read()
    s = s.replace("import androidx.activity.ComponentActivity", "import androidx.fragment.app.FragmentActivity")
    s = s.replace("class MainActivity : ComponentActivity()", "class MainActivity : FragmentActivity()")
    s = s.replace("Icons.Default.Menu", "Icons.Default.Home")
    s = s.replace("androidx.compose.material.icons.Icons.Default.Menu", "androidx.compose.material.icons.Icons.Default.Home")
    if "import androidx.compose.material.icons.Icons" not in s:
        s = s.replace("package ir.nabzbourse.app", "package ir.nabzbourse.app\nimport androidx.compose.material.icons.Icons")
    if "import androidx.compose.material.icons.filled.Home" not in s:
        s = s.replace("import androidx.compose.material.icons.Icons", "import androidx.compose.material.icons.Icons\nimport androidx.compose.material.icons.filled.Home")
    if "BiometricHelper.isAvailable" not in s:
        s = s.replace(
            "        setContent {\n            CompositionLocalProvider",
            "        setContent {\n            var unlocked by remember { mutableStateOf(!BiometricHelper.isAvailable(this@MainActivity)) }\n            if (!unlocked) {\n                LaunchedEffect(Unit) {\n                    BiometricHelper.authenticate(this@MainActivity, { unlocked = true }, { })\n                }\n            }\n            if (unlocked) {\n                CompositionLocalProvider"
        )
        s = s.replace("            }\n        }\n    }\n}", "            }\n            }\n        }\n    }\n}")
    open(main, "w", encoding="utf-8").write(s)

# 5. Gradle deps + compose plugin
app_gradle = "./project/app/build.gradle.kts"
root_gradle = "./project/build.gradle.kts"

if os.path.exists(root_gradle):
    rg = open(root_gradle, encoding="utf-8").read()
    if "kotlin.plugin.compose" not in rg:
        rg = rg.replace(
            'id("org.jetbrains.kotlin.android") version "2.0.20" apply false',
            'id("org.jetbrains.kotlin.android") version "2.0.20" apply false\n    id("org.jetbrains.kotlin.plugin.compose") version "2.0.20" apply false'
        )
        open(root_gradle, "w", encoding="utf-8").write(rg)

if os.path.exists(app_gradle):
    ag = open(app_gradle, encoding="utf-8").read()
    if "kotlin.plugin.compose" not in ag:
        ag = ag.replace(
            'id("org.jetbrains.kotlin.android")',
            'id("org.jetbrains.kotlin.android")\n    id("org.jetbrains.kotlin.plugin.compose")',
            1
        )
        open(app_gradle, "w", encoding="utf-8").write(ag)
    ag = re.sub(r'^(\s*kotlinCompilerExtensionVersion.*)$', r'// \1', ag, flags=re.MULTILINE)
    open(app_gradle, "w", encoding="utf-8").write(ag)

    g = open(app_gradle, encoding="utf-8").read()
    if "androidx.biometric" not in g:
        g += '\ndependencies {\n    implementation("androidx.biometric:biometric:1.1.0")\n    implementation("androidx.fragment:fragment-ktx:1.8.5")\n}\n'
        open(app_gradle, "w", encoding="utf-8").write(g)

# 6. Fix TsetmcRepository: multiple base URLs + proper error logging
repo = JAVA + "/data/TsetmcRepository.kt"
if os.path.exists(repo):
    r = open(repo, encoding="utf-8").read()
    r = r.replace(
        "} catch (e: Exception) { emptyList() }",
        "} catch (e: Exception) { android.util.Log.e(\"Tsetmc\", \"search error\", e); emptyList() }"
    )
    r = r.replace(
        "} catch (e: Exception) { null }",
        "} catch (e: Exception) { android.util.Log.e(\"Tsetmc\", \"quote error\", e); null }"
    )
    if "cdn.tsetmc.com" in r:
        r = r.replace('"https://cdn.tsetmc.com/"', '"https://cdn.tsetmc.com/api/"')
        # remove duplicate api/ from paths if they exist
        r = r.replace("api/Instrument/", "Instrument/")
        r = r.replace("api/ClosingPrice/", "ClosingPrice/")
    open(repo, "w", encoding="utf-8").write(r)

# 7. Fix TsetmcApi paths if base includes /api/
api_file = JAVA + "/data/TsetmcApi.kt"
if os.path.exists(api_file):
    a = open(api_file, encoding="utf-8").read()
    a = a.replace('@GET("api/Instrument/', '@GET("Instrument/')
    a = a.replace('@GET("api/ClosingPrice/', '@GET("ClosingPrice/')
    open(api_file, "w", encoding="utf-8").write(a)

print("Fix completed.")
