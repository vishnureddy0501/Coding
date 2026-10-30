import java.sql.*;

import java.util.concurrent.*;

public class UserRepository {

    private final DataSource dataSource;
    public UserRepository(DataSource dataSource) {
        this.dataSource = dataSource;
    }

    /**
     * 
     * Finds a user by ID from the database.
     * 
     * Returns null if user not found.
     * 
     */

    public User getUserById(int userId) {
        Connection conn = dataSource.getConnection();

        try {
            String query = "SELECT id, name, email FROM users WHERE id = ?";
            PreparedStatement stmt = conn.prepareStatement(query);
            stmt.setInt(1, userId);

            ResultSet rs = stmt.executeQuery();

            if (rs.next()) {
                User user = new User(
                        rs.getInt("id"),
                        rs.getString("name"),
                        rs.getString("email")
                );
                rs.close();
                stmt.close();
                conn.close();
                return user;
            } else {
                rs.close();
                stmt.close();
                conn.close();
                return null;

            }

        } catch (SQLException e) {
            e.printStackTrace();
            return null;
        } finally () {
            rs.close();
            stmt.close();
            conn.close();
        }

    }

    /**
     * 
     * Creates a new user in the database.
     * 
     * Returns the generated user ID.
     * 
     */

    public int createUser(String name, String email) {

        try {

            Connection conn = dataSource.getConnection();

            String query = "INSERT INTO users (name, email) VALUES (?, ?)";

            PreparedStatement stmt = conn.prepareStatement(query, Statement.RETURN_GENERATED_KEYS);

            stmt.setString(1, name);

            stmt.setString(2, email);

            stmt.executeUpdate();

            ResultSet rs = stmt.getGeneratedKeys();

            int userId = 0;

            if (rs.next()) {

                userId = rs.getInt(1);

            }

            rs.close();

            stmt.close();

            conn.close();

            return userId;

        } catch (SQLException e) {
            rs.close();
            stmt.close();
            conn.close();
            e.printStackTrace();
            return -1;

        }

    }

    public static class User {
        public final int id;

        public final String name;

        public final String email;

        public User(int id, String name, String email) {

            this.id = id;

            this.name = name;

            this.email = email;

        }

    }

}