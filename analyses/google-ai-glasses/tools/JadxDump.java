import jadx.api.JadxArgs;
import jadx.api.JadxDecompiler;
import java.io.File;

public class JadxDump {
    public static void main(String[] a) throws Exception {
        JadxArgs args = new JadxArgs();
        args.setInputFile(new File(a[0]));
        args.setOutDir(new File(a[1]));
        args.setThreadsCount(Integer.parseInt(a.length > 2 ? a[2] : "8"));
        args.setShowInconsistentCode(true);
        args.setDeobfuscationOn(false);
        try (JadxDecompiler jadx = new JadxDecompiler(args)) {
            jadx.load();
            jadx.save();
        }
        System.out.println("done");
    }
}
