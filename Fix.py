import os, glob, re

APP = "./project/app/src/main"
JAVA = APP + "/java/ir/nabzbourse/app"
RES = APP + "/res"

# 1. Icon
src_icon = "./icon.png"
if os.path.exists(src_icon):
    icon_bytes = open(src_icon, "rb").read()
    for d in ["mipmap-mdpi", "mipmap-hdpi", "mipmap-xhdpi", "mipmap-xxhdpi", "mipmap-xxxhdpi"]:
        folder = RES + "/" + d
        os.makedirs(folder, exist_ok=True)
        open(folder + "/ic_launcher.png", "wb").write(icon_bytes)
    print("Icon copied.")
else:
    print("WARNING: icon.png missing.")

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
    if "android:roundIcon=" in m:
        m = re.sub(r'android:roundIcon="[^"]*"', 'android:roundIcon="@mipmap/ic_launcher"', m)
    else:
        m = m.replace('android:icon="@mipmap/ic_launcher"', 'android:icon="@mipmap/ic_launcher"\n        android:roundIcon="@mipmap/ic_launcher"')
    open(manifest, "w", encoding="utf-8").write(m)

# 2. Theme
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

# 5. Gradle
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

# 6. REWRITE TsetmcRepository with proxy + history method
repo = JAVA + "/data/TsetmcRepository.kt"
repo_code = "package ir.nabzbourse.app.data\n\n"
repo_code += "import android.util.Log\n"
repo_code += "import com.google.gson.Gson\n"
repo_code += "import okhttp3.OkHttpClient\n"
repo_code += "import okhttp3.Request\n"
repo_code += "import java.util.concurrent.TimeUnit\n\n"
repo_code += "object TsetmcRepository {\n"
repo_code += "    private val client = OkHttpClient.Builder()\n"
repo_code += "        .connectTimeout(20, TimeUnit.SECONDS)\n"
repo_code += "        .readTimeout(30, TimeUnit.SECONDS)\n"
repo_code += "        .build()\n"
repo_code += "    private val gson = Gson()\n"
repo_code += "    private fun proxied(target: String): String {\n"
repo_code += "        return \"https://api.allorigins.win/raw?url=\" + android.net.Uri.encode(target)\n"
repo_code += "    }\n"
repo_code += "    private fun fetch(url: String): String? {\n"
repo_code += "        return try {\n"
repo_code += "            val req = Request.Builder().url(url).header(\"User-Agent\", \"Mozilla/5.0\").build()\n"
repo_code += "            val res = client.newCall(req).execute()\n"
repo_code += "            val body = res.body?.string()\n"
repo_code += "            Log.d(\"Tsetmc\", \"URL=$url code=${res.code} bodyLen=${body?.length}\")\n"
repo_code += "            if (res.isSuccessful) body else null\n"
repo_code += "        } catch (e: Exception) {\n"
repo_code += "            Log.e(\"Tsetmc\", \"fetch failed $url\", e)\n"
repo_code += "            null\n"
repo_code += "        }\n"
repo_code += "    }\n"
repo_code += "    private fun fetchTsetmc(path: String): String? {\n"
repo_code += "        val direct = \"https://cdn.tsetmc.com/\" + path\n"
repo_code += "        var body = fetch(direct)\n"
repo_code += "        if (body != null && body.trim().startsWith(\"{\")) return body\n"
repo_code += "        Log.d(\"Tsetmc\", \"direct failed, trying proxy\")\n"
repo_code += "        body = fetch(proxied(direct))\n"
repo_code += "        return if (body != null && body.trim().startsWith(\"{\")) body else null\n"
repo_code += "    }\n"
repo_code += "    suspend fun search(query: String): List<Stock> {\n"
repo_code += "        val body = fetchTsetmc(\"api/Instrument/GetInstrumentSearch/$query\")\n"
repo_code += "        if (body == null) return emptyList()\n"
repo_code += "        return try {\n"
repo_code += "            val resp = gson.fromJson(body, TsetmcSearchResponse::class.java)\n"
repo_code += "            resp.instrumentSearch.map {\n"
repo_code += "                Stock(symbol = it.lVal18AFC, name = it.lVal30, price = 0, changePercent = 0.0, volume = 0, insCode = it.insCode)\n"
repo_code += "            }\n"
repo_code += "        } catch (e: Exception) {\n"
repo_code += "            Log.e(\"Tsetmc\", \"search parse error\", e)\n"
repo_code += "            emptyList()\n"
repo_code += "        }\n"
repo_code += "    }\n"
repo_code += "    suspend fun quote(insCode: String): Stock? {\n"
repo_code += "        val body = fetchTsetmc(\"api/ClosingPrice/GetClosingPriceInfo/$insCode\")\n"
repo_code += "        if (body == null) return null\n"
repo_code += "        return try {\n"
repo_code += "            val q = gson.fromJson(body, TsetmcQuoteResponse::class.java).closingPriceInfo\n"
repo_code += "            val lastToman = (q.pDrCotVal / 10).toLong()\n"
repo_code += "            val prevToman = (q.priceYesterday / 10).toLong()\n"
repo_code += "            val changePct = if (prevToman > 0) ((lastToman - prevToman).toDouble() / prevToman * 100) else 0.0\n"
repo_code += "            Stock(symbol = q.lVal18AFC, name = q.lVal30, price = lastToman, changePercent = changePct, volume = q.qTotTran5J, insCode = insCode)\n"
repo_code += "        } catch (e: Exception) {\n"
repo_code += "            Log.e(\"Tsetmc\", \"quote parse error\", e)\n"
repo_code += "            null\n"
repo_code += "        }\n"
repo_code += "    }\n"
repo_code += "    suspend fun history(insCode: String, top: Int = 0): List<TsetmcDaily> {\n"
repo_code += "        val body = fetchTsetmc(\"api/ClosingPrice/GetClosingPriceDailyList/$insCode/$top\")\n"
repo_code += "        if (body == null) return emptyList()\n"
repo_code += "        return try {\n"
repo_code += "            gson.fromJson(body, TsetmcHistoryResponse::class.java).closingPriceDaily\n"
repo_code += "        } catch (e: Exception) {\n"
repo_code += "            Log.e(\"Tsetmc\", \"history parse error\", e)\n"
repo_code += "            emptyList()\n"
repo_code += "        }\n"
repo_code += "    }\n"
repo_code += "    suspend fun marketWatch(): List<Stock> {\n"
repo_code += "        val body = fetchTsetmc(\"api/ClosingPrice/GetMarketWatch?market=0&withBestLimits=false\")\n"
repo_code += "        if (body == null) return emptyList()\n"
repo_code += "        return try {\n"
repo_code += "            val resp = gson.fromJson(body, TsetmcMarketWatchResponse::class.java)\n"
repo_code += "            resp.marketwatch.map {\n"
repo_code += "                val last = (it.pDrCotVal / 10).toLong()\n"
repo_code += "                val prev = (it.priceYesterday / 10).toLong()\n"
repo_code += "                val pct = if (prev > 0) ((last - prev).toDouble() / prev * 100) else 0.0\n"
repo_code += "                Stock(symbol = it.lVal18AFC, name = it.lVal30, price = last, changePercent = pct, volume = it.qTotTran5J, insCode = it.insCode)\n"
repo_code += "            }\n"
repo_code += "        } catch (e: Exception) {\n"
repo_code += "            Log.e(\"Tsetmc\", \"marketWatch parse error\", e)\n"
repo_code += "            emptyList()\n"
repo_code += "        }\n"
repo_code += "    }\n"
repo_code += "}\n"
open(repo, "w", encoding="utf-8").write(repo_code)

print("Fix completed.")
