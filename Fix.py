import os, glob

APP = "./project/app/src/main"

# اصلاح Menu در MainActivity.kt
main = f"{APP}/java/ir/nabzbourse/app/MainActivity.kt"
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
    print("MainActivity.kt patched.")

# اضافه کردن وابستگی biometric
gradle = "./project/app/build.gradle.kts"
if os.path.exists(gradle):
    g = open(gradle, encoding="utf-8").read()
    if "androidx.biometric" not in g:
        g += '\ndependencies {\n    implementation("androidx.biometric:biometric:1.1.0")\n}\n'
        open(gradle, "w", encoding="utf-8").write(g)
        print("Biometric dependency added.")
