// 06_switch_to_c.js
// Restore Setup C: RBAC Only

db = db.getSiblingDB("university_db");

// Restore lecturer roles
db.updateUser("L001", { roles: ["lecturer_role"] });
db.updateUser("L002", { roles: ["lecturer_role"] });

// Restore student roles
db.updateUser("S00001", { roles: ["student_role"] });
db.updateUser("S00002", { roles: ["student_role"] });

// Restore administrator role
db.updateUser("uni_admin", {
    roles: [
        { role: "readWrite", db: "university_db" }
    ]
});

// Verify assigned roles
print("=== Setup C: Test User Roles ===");

for (const username of [
    "L001", "L002", "S00001", "S00002", "uni_admin"
]) {
    print(username);
    printjson(db.getUser(username).roles);
}

print("Successfully switched to Setup C.");