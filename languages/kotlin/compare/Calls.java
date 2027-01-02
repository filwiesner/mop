import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;
import org.jetbrains.kotlin.backend.common.extensions.IrGenerationExtension;
import org.jetbrains.kotlin.cli.common.ExitCode;
import org.jetbrains.kotlin.cli.jvm.K2JVMCompiler;
import org.jetbrains.kotlin.compiler.plugin.CompilerPluginRegistrar;
import org.jetbrains.kotlin.config.CompilerConfiguration;
import org.jetbrains.kotlin.ir.*;
import org.jetbrains.kotlin.ir.declarations.*;
import org.jetbrains.kotlin.ir.expressions.*;
import org.jetbrains.kotlin.ir.util.*;
import org.jetbrains.kotlin.ir.visitors.IrVisitor;

/**
 * Prints which function each call is to, as the Kotlin compiler sees it. It compiles the code, with itself as a plugin that
 * looks at the result.
 */
public class Calls extends CompilerPluginRegistrar {
  /** Usage: Calls PLUGIN_FOLDER CLASS_PATH OUT_FOLDER FOLDER... Writes NAME.official for each folder, which is compiled on its own. */
  public static void main(String[] args) throws IOException {
    var out = Path.of(args[2]);
    for (var folder : Arrays.asList(args).subList(3, args.length)) {
      var name = Path.of(folder).getFileName().toString();
      var all = new ArrayList<>(List.of("-Xplugin=" + args[0], "-no-stdlib", "-no-reflect", "-nowarn", "-cp", args[1], "-d", out.resolve("classes").resolve(name).toString()));
      try (var files = Files.list(Path.of(folder))) {
        files.map(Path::toString).filter(f -> f.endsWith(".kt")).sorted().forEach(all::add);
      }
      // The compiler loads this class again as a plugin, which prints to the same place.
      try (var official = new PrintStream(out.resolve(name + ".official").toFile(), "UTF-8")) {
        System.setOut(official);
        if (new K2JVMCompiler().exec(System.err, all.toArray(new String[0])) != ExitCode.OK) {
          System.err.println(name + " doesn't compile");
          System.exit(1);
        }
      }
    }
    System.exit(0);
  }

  @Override public String getPluginId() { return "mop.calls"; }
  @Override public boolean getSupportsK2() { return true; }
  @Override public void registerExtensions(ExtensionStorage storage, CompilerConfiguration c) {
    storage.registerExtension(IrGenerationExtension.Companion, (IrGenerationExtension) (module, context) -> {
      for (var f : module.getFiles()) print(f);
    });
  }

  static void print(IrFile file) {
    var entry = file.getFileEntry();
    var src = read(entry);
    file.acceptChildren(new IrVisitor<kotlin.Unit, Object>() {
      @Override public kotlin.Unit visitElement(IrElement e, Object data) {
        e.acceptChildren(this, data);
        return kotlin.Unit.INSTANCE;
      }
      @Override public kotlin.Unit visitCall(IrCall call, Object data) {
        // A call starts at the name. Operators and properties are calls here as well.
        var name = Pattern.compile("(`[^`]+`|\\w+)\\s*(<[^()]*>)?\\s*[({]", Pattern.UNICODE_CHARACTER_CLASS).matcher(src);
        var origin = call.getOrigin();
        if (call.getStartOffset() >= 0 && (origin == null || origin == IrStatementOrigin.Companion.getINVOKE())
            && name.region(call.getStartOffset(), src.length()).lookingAt()) {
          System.out.println(new File(entry.getName()).getName() + "\t" + place(entry, call.getStartOffset()) + "\t" + name.group(1).replace("`", "") + "\t" + target(call));
        }
        return visitElement(call, data);
      }
    }, null);
  }

  /** Where the function is declared, or `outside` when that's in a library. */
  static String target(IrCall call) {
    IrSimpleFunction f = call.getSymbol().getOwner();
    // What a class has from the ones it extends, or from what's after `by`, is repeated in it.
    while (f.isFakeOverride() || f.getOrigin() == IrDeclarationOrigin.Companion.getDELEGATED_MEMBER()) f = f.getOverriddenSymbols().get(0).getOwner();
    IrDeclarationParent p = f.getParent();
    while (p instanceof IrDeclaration d) p = d.getParent();
    if (!(p instanceof IrFile file) || f.getStartOffset() < 0) return "outside";
    var src = read(file.getFileEntry());
    var name = Pattern.compile("\\bfun\\b[^\\n]*?(?<![\\w`])(`?" + Pattern.quote(f.getName().asString()) + "`?)\\s*\\(", Pattern.UNICODE_CHARACTER_CLASS).matcher(src);
    if (!name.find(f.getStartOffset()) || name.end() > f.getEndOffset()) return "outside";
    return new File(file.getFileEntry().getName()).getName() + " " + place(file.getFileEntry(), name.start(1));
  }

  /** The line and column, which counts bytes like mop does. */
  static String place(IrFileEntry f, int offset) {
    var before = read(f).substring(offset - f.getColumnNumber(offset), offset);
    return (f.getLineNumber(offset) + 1) + ":" + (before.getBytes(java.nio.charset.StandardCharsets.UTF_8).length + 1);
  }

  static String read(IrFileEntry f) {
    try {
      return Files.readString(Path.of(f.getName()));
    } catch (IOException e) {
      throw new UncheckedIOException(e);
    }
  }
}
