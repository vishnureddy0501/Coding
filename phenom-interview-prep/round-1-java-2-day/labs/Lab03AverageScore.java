public class Lab03AverageScore {
    static double average(int[] scores) {
        int total = 0;
        for (int score : scores) {
            total += score;
        }
        return total / scores.length;
    }

    public static void main(String[] args) {
        expectClose(85.5, average(new int[]{80, 91}), "fractional average");
        expectClose(0.0, average(new int[]{}), "empty scores");
        System.out.println("Lab 3 passed");
    }

    private static void expectClose(double expected, double actual, String testName) {
        if (Math.abs(expected - actual) > 0.0001) {
            throw new AssertionError(testName + ": expected=" + expected + ", actual=" + actual);
        }
    }
}
