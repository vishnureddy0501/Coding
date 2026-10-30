import java.util.ArrayList;
import java.util.List;

public class Lab04RemoveInvalid {
    static List<String> cleanSkills(List<String> skills) {
        for (String skill : skills) {
            if (skill == null || skill.isBlank()) {
                skills.remove(skill);
            }
        }
        return skills;
    }

    public static void main(String[] args) {
        List<String> input = new ArrayList<>(List.of("Java", "", "SQL", " ", "DSA"));
        expectEquals(List.of("Java", "SQL", "DSA"), cleanSkills(input), "remove blank skills");
        System.out.println("Lab 4 passed");
    }

    private static void expectEquals(Object expected, Object actual, String testName) {
        if (!expected.equals(actual)) {
            throw new AssertionError(testName + ": expected=" + expected + ", actual=" + actual);
        }
    }
}
