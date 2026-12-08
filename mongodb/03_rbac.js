db = db.getSiblingDB("university_db");

// Setup C: Role-Based Access Control (RBAC Only)

// Create lecturer role
db.createRole({
    role: "lecturer_role",
    privileges: [
        {
            resource: {
                db: "university_db",
                collection: "academic_records"
            },
            actions: ["find"]
        },
        {
            resource: {
                db: "university_db",
                collection: "teaching_assignments"
            },
            actions: ["find"]
        }
    ],
    roles: []
});

// Create student role
db.createRole({
    role: "student_role",
    privileges: [
        {
            resource: {
                db: "university_db",
                collection: "academic_records"
            },
            actions: ["find"]
        }
    ],
    roles: []
});

// Create university administrator
db.createUser({
    user: "uni_admin",
    pwd: passwordPrompt(),
    roles: [
        {
            role: "readWrite",
            db: "university_db"
        }
    ]
});

// Create Lecturer A
db.createUser({
    user: "L001",
    pwd: passwordPrompt(),
    roles: ["lecturer_role"]
});

// Create Lecturer B
db.createUser({
    user: "L002",
    pwd: passwordPrompt(),
    roles: ["lecturer_role"]
});

// Create Student A
db.createUser({
    user: "S00001",
    pwd: passwordPrompt(),
    roles: ["student_role"]
});

// Create Student B
db.createUser({
    user: "S00002",
    pwd: passwordPrompt(),
    roles: ["student_role"]
});

// Verify roles and users
print("Created roles:");
printjson(db.getRoles({ showPrivileges: true }));

print("Created users:");
printjson(db.getUsers());
