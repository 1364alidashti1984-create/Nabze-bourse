import os, glob, re

APP = "./project/app/src/main"
JAVA = APP + "/java/ir/nabzbourse/app"

# ۱. اصلاح پلاگین Compose (بدون تکراری شدن)
root_gradle = "./project/build.gradle.kts"
app_gradle = "./project/app/build.gradle.kts"

if os.path.exists(root_gradle):
    rg = open(root_gradle, encoding="utf-8").read()
    # فقط اگر اصلاً وجود ندارد، اضافه کن
    if "kotlin.plugin.compose" not in rg:
        rg = rg.replace(
            'id("org.jetbrains.kotlin.android") version "2.0.20" apply false',
            'id("org.jetbrains.kotlin.android") version "2.0.20" apply false\n    id("org.jetbrains.kotlin.plugin.compose") version "2.0.20" apply false'
        )
        open(root_gradle, "w", encoding="utf-8").write(rg)
        print("Root build.gradle.kts: compose plugin added.")
    else:
        print("Root build.gradle.kts: compose plugin already present.")

if os.path.exists(app_gradle):
    ag = open(app_gradle, encoding="utf-8").read()
    # اعمال در app فقط اگر وجود ندارد
    if "kotlin.plugin.compose" not in ag:
        ag = ag.replace(
            'id("org.jetbrains.kotlin.android")',
            'id("org.jetbrains.kotlin.android")\n    id("org.jetbrains.kotlin.plugin.compose")',
            1
        )
        open(app_gradle, "w", encoding="utf-8").write(ag)
        print("app/build.gradle.kts: compose plugin applied.")
    else:
        print("app/build.gradle.kts: compose plugin already present.")
    # کامنت کردن kotlinCompilerExtensionVersion
    ag = open(app_gradle, encoding="utf-8").read()
    ag = re.sub(r'^(\s*kotlinCompilerExtensionVersion.*)$', r'// \1', ag, flags=re.MULTILINE)
    open(app_gradle, "w", encoding="utf-8").write(ag)

# ۲. اصلاح MainActivity (Menu -> Home + import)
main = JAVA + "/MainActivity.kt"
if os.path.exists(main):
    s = open(main, encoding="utf-8").read()
    s = s.replace("Icons.Default.Menu", "Icons.Default.Home")
    s = s.replace("androidx.compose.material.icons.Icons.Default.Menu",
                  "androidx.compose.material.icons.Icons.Default.Home")
    if "import androidx.compose.material.icons.Icons" not in s:
        s = s.replace("package ir.nabzbourse.app",
                      "package ir.nabzbourse.app\nimport androidx.compose.material.icons.Icons")
    if "import androidx.compose.material.icons.filled.Home" not in s:
        s = s.replace("import androidx.compose.material.icons.Icons",
                      "import androidx.compose.material.icons.Icons\nimport androidx.compose.material.icons.filled.Home")
    open(main, "w", encoding="utf-8").write(s)
    print("MainActivity patched.")

# ۳. وابستگی biometric
if os.path.exists(app_gradle):
    g = open(app_gradle, encoding="utf-8").read()
    if "androidx.biometric" not in g:
        g += '\ndependencies {\n    implementation("androidx.biometric:biometric:1.1.0")\n    implementation("androidx.fragment:fragment-ktx:1.8.5")\n}\n'
        open(app_gradle, "w", encoding="utf-8").write(g)
        print("Biometric deps added.")
