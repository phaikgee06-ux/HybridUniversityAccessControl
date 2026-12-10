// 04_queries.js
// MongoDB Evaluation Queries
// Database: university_db

// Setup C: Role-Based Access Control (RBAC)
// Setup D: Hybrid Access Control (RBAC + Record-Level Restrictions)

// Execute each query separately using the corresponding
// authenticated user and access control setup.

// SETUP C: RBAC

// Q1: Student retrieves their own academic records
// Authenticated user: S00001
function setupC_Q1() {
    return db.academic_records.find({
        student_id: "S00001"
    }).toArray();
}

// Q2: Lecturer retrieves records for assigned courses
// Authenticated user: L001
function setupC_Q2() {
    const courses = db.teaching_assignments.find({
        lecturer_id: "L001"
    }).toArray().map(t => t.course_id);

    return db.academic_records.find({
        course_id: { $in: courses }
    }).toArray();
}

// Q3: Administrator retrieves records for course C001
// Authenticated user: uni_admin
function setupC_Q3() {
    return db.academic_records.find({
        course_id: "C001"
    }).toArray();
}

// SETUP D: HYBRID ACCESS CONTROL

// Q1: Student retrieves their own academic records
// Authenticated user: S00001
function setupD_Q1() {
    return db.academic_records_view.find({}).toArray();
}

// Q2: Lecturer retrieves records for assigned courses
// Authenticated user: L001
function setupD_Q2() {
    return db.academic_records_view.find({}).toArray();
}

// Q3: Administrator retrieves records for course C001
// Authenticated user: uni_admin
function setupD_Q3() {
    return db.academic_records_view.find({
        course_id: "C001"
    }).toArray();
}