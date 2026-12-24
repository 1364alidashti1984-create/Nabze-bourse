import re

p = "./project/app/src/main/java/ir/nabzbourse/app/MainActivity.kt"
with open(p, encoding="utf-8") as f:
    s = f.read()

# جایگزینی آیکون ناشناخته Menu با Home
s = s.replace("Icons.Default.Menu", "Icons.Default.Home")
s = s.replace("androidx.compose.material.icons.Icons.Default.Menu", "androidx.compose.material.icons.Icons.Default.Home")

# اطمینان از وجود import های لازم
if "import androidx.compose.material.icons.Icons" not in s:
    s = s.replace(
        "package ir.nabzbourse.app",
        "package ir.nabzbourse.app\nimport androidx.compose.material.icons.Icons"
    )
if "import androidx.compose.material.icons.filled.Home" not in s:
    s = s.replace(
        "import androidx.compose.material.icons.Icons",
        "import androidx.compose.material.icons.Icons\nimport androidx.compose.material.icons.filled.Home"
    )

with open(p, "w", encoding="utf-8") as f:
    f.write(s)
print("Patched MainActivity.kt")
