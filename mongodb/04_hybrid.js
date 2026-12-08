// Setup D: Hybrid RBAC + Document-Level Access Control
// Run after Setup C and loading teaching_assignments.
// Execute as the MongoDB setup administrator.

db = db.getSiblingDB("university_db");

{
    const lecturers = ["L001", "L002"];
    const students = ["S00001", "S00002"];
    const testUsers = ["uni_admin", ...lecturers, ...students];

    // Check that the Setup C users exist.
    for (const username of testUsers) {
        if (!db.getUser(username)) {
            throw new Error("Missing Setup C user: " + username);
        }
    }

    // Check that the required collections exist.
    for (const name of ["academic_records", "teaching_assignments"]) {
        if (!db.getCollectionNames().includes(name)) {
            throw new Error("Missing collection: " + name);
        }
    }

    // Helper function to create or update roles.
    function configureRole(roleName, privileges = []) {
        if (db.getRole(roleName)) {
            db.updateRole(roleName, {
                privileges: privileges,
                roles: []
            });
        } else {
            db.createRole({
                role: roleName,
                privileges: privileges,
                roles: []
            });
        }
    }

    // Create course and student roles

    const courseIds = db.teaching_assignments.distinct("course_id");

    // Create course label roles.
    for (const courseId of courseIds) {
        configureRole("course_" + courseId);
    }

    // Create student label roles.
    for (const studentId of students) {
        configureRole("student_" + studentId);
    }

    print("Step 7.2: Label roles configured.");

    // Create the role-aware view

    const pipeline = [
        {
            $match: {
                $expr: {
                    $or: [
                        {
                            $in: [
                                "admin_view",
                                "$$USER_ROLES.role"
                            ]
                        },
                        {
                            $in: [
                                { $concat: ["course_", "$course_id"] },
                                "$$USER_ROLES.role"
                            ]
                        },
                        {
                            $in: [
                                { $concat: ["student_", "$student_id"] },
                                "$$USER_ROLES.role"
                            ]
                        }
                    ]
                }
            }
        }
    ];

    const existingView =
        db.getCollectionInfos({ name: "academic_records_view" })[0];

    if (!existingView) {
        assert.commandWorked(
            db.createView(
                "academic_records_view",
                "academic_records",
                pipeline
            )
        );
    } else if (existingView.type === "view") {
        assert.commandWorked(
            db.runCommand({
                collMod: "academic_records_view",
                viewOn: "academic_records",
                pipeline: pipeline
            })
        );
    } else {
        throw new Error(
            "academic_records_view exists but is not a view."
        );
    }

    print("Step 7.3: Role-aware view configured.");

    // Create hybrid access roles

    const viewPrivileges = [
        {
            resource: {
                db: "university_db",
                collection: "academic_records_view"
            },
            actions: ["find"]
        }
    ];

    // Create role for lecturers and students.
    configureRole("hybrid_reader_role", viewPrivileges);

    // Create administrator view role.
    configureRole("admin_view", viewPrivileges);

    print("Step 7.4: Hybrid access roles configured.");

    // Assign hybrid roles to users


    // Assign lecturer roles according to teaching assignments.
    for (const lecturerId of lecturers) {

        const assignedCourses = db.teaching_assignments.distinct(
            "course_id",
            { lecturer_id: lecturerId }
        );

        const roles = [
            "hybrid_reader_role",
            ...assignedCourses.map(id => "course_" + id)
        ];

        if (assignedCourses.length === 0) {
            print("WARNING: No teaching assignments for " + lecturerId);
        }

        // Replace Setup C roles to prevent direct collection access.
        db.updateUser(lecturerId, {
            roles: roles
        });

        print(lecturerId + ": " + roles.join(", "));
    }

    // Assign each student their own student label role.
    for (const studentId of students) {

        const roles = [
            "hybrid_reader_role",
            "student_" + studentId
        ];

        // Replace Setup C roles to prevent direct collection access.
        db.updateUser(studentId, {
            roles: roles
        });

        print(studentId + ": " + roles.join(", "));
    }

    // Grant the administrator access to all records through the view.
    // Retain the administrator's existing permissions.
    const admin = db.getUser("uni_admin");

    if (!admin.roles.some(
        r => r.role === "admin_view" && r.db === "university_db"
    )) {
        db.grantRolesToUser("uni_admin", ["admin_view"]);
    }

    print("Step 7.5: Hybrid roles assigned.");

    // Verification

    print("=== Setup D: Test user roles ===");

    for (const username of testUsers) {
        print(username);
        printjson(db.getUser(username).roles);
    }

    print("=== Role-aware view ===");

    printjson(
        db.getCollectionInfos({ name: "academic_records_view" })
    );

    print("Setup D configuration completed.");
}