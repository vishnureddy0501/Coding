import java.util.HashMap;
import java.util.Map;

public class Lab01NullProfile {
    private static final Map<Integer, String> NAMES = new HashMap<>();

    static {
        NAMES.put(1, "Asha");
        NAMES.put(2, "Ravi");
    }

    static String displayName(int candidateId) {
        String name = NAMES.get(candidateId);
        return name.toUpperCase();
    }

    public static void main(String[] args) {
        expectEquals("ASHA", displayName(1), "known candidate");
        expectEquals("UNKNOWN", displayName(99), "missing candidate");
        System.out.println("Lab 1 passed");
    }

    private static void expectEquals(Object expected, Object actual, String testName) {
        if (!java.util.Objects.equals(expected, actual)) {
            throw new AssertionError(testName + ": expected=" + expected + ", actual=" + actual);
        }
    }
}
