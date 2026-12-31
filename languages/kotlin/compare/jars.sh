# Downloads the Kotlin compiler into lib/, once, and sets `cp` to its class path. For the scripts next to this one, which set
# `here` first.
kotlin=2.3.21
lib="$here/lib"
mkdir -p "$lib"
cp=""
for a in org/jetbrains/kotlin/kotlin-compiler-embeddable/$kotlin org/jetbrains/kotlin/kotlin-stdlib/$kotlin \
  org/jetbrains/kotlin/kotlin-script-runtime/$kotlin org/jetbrains/kotlin/kotlin-reflect/1.6.10 \
  org/jetbrains/kotlinx/kotlinx-coroutines-core-jvm/1.8.0 org/jetbrains/annotations/13.0; do
  version=${a##*/}
  name=$(basename "${a%/*}")
  jar="$lib/$name-$version.jar"
  if [ ! -f "$jar" ]; then
    curl -fsSL "https://repo1.maven.org/maven2/$a/$name-$version.jar" -o "$jar.part"
    mv "$jar.part" "$jar"
  fi
  cp="$cp:$jar"
done
