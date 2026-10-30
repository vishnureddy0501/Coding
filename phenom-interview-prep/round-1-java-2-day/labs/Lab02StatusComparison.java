public class Lab02StatusComparison {
    static boolean canApply(String status) {
        return status == "OPEN";
    }

    public static void main(String[] args) {
        expectTrue(canApply("OPEN"), "literal status");
        expectTrue(canApply(new String("OPEN")), "status loaded from external data");
        expectFalse(canApply("CLOSED"), "closed status");
        expectFalse(canApply(null), "missing status");
        System.out.println("Lab 2 passed");
    }

    private static void expectTrue(boolean actual, String testName) {
        if (!actual) throw new AssertionError(testName + ": expected true");
    }

    private static void expectFalse(boolean actual, String testName) {
        if (actual) throw new AssertionError(testName + ": expected false");
    }
}
