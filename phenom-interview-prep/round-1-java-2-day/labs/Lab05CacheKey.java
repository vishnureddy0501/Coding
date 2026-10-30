import java.util.HashMap;
import java.util.Map;

public class Lab05CacheKey {
    private static final Map<Integer, String> CACHE = new HashMap<>();

    static String getProfile(int userId, boolean includePrivate) {
        if (CACHE.containsKey(userId)) {
            return CACHE.get(userId);
        }

        String profile = includePrivate
                ? "user=" + userId + ";email=private@example.com"
                : "user=" + userId;
        CACHE.put(userId, profile);
        return profile;
    }

    public static void main(String[] args) {
        String privateView = getProfile(7, true);
        String publicView = getProfile(7, false);

        expectContains(privateView, "email=", "private view includes email");
        expectNotContains(publicView, "email=", "public view must not expose email");
        System.out.println("Lab 5 passed");
    }

    private static void expectContains(String actual, String part, String testName) {
        if (!actual.contains(part)) {
            throw new AssertionError(testName + ": actual=" + actual);
        }
    }

    private static void expectNotContains(String actual, String part, String testName) {
        if (actual.contains(part)) {
            throw new AssertionError(testName + ": actual=" + actual);
        }
    }
}
