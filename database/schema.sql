
PRAGMA foreign_keys = ON;

-- 1. Les referentiels de securite
CREATE TABLE IF NOT EXISTS frameworks (
    framework_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    version TEXT NOT NULL,
    description TEXT,
    UNIQUE(name, version)
);

-- 2. Le catalogue des controles
CREATE TABLE IF NOT EXISTS controls (
    control_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    domain TEXT NOT NULL,
    description TEXT,
    objective TEXT,
    recommendation TEXT
);

-- 3. Les correspondances entre controles et referentiels
CREATE TABLE IF NOT EXISTS mappings (
    mapping_id INTEGER PRIMARY KEY AUTOINCREMENT,
    control_id TEXT NOT NULL,
    framework_id INTEGER NOT NULL,
    requirement_ref TEXT NOT NULL,
    justification TEXT,
    FOREIGN KEY(control_id) REFERENCES controls(control_id),
    FOREIGN KEY(framework_id) REFERENCES frameworks(framework_id),
    UNIQUE(control_id, framework_id, requirement_ref)
);

-- 4. Les evaluations
CREATE TABLE IF NOT EXISTS assessments (
    assessment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    control_id TEXT NOT NULL,
    organization TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'NOT_ASSESSED'
        CHECK(status IN (
            'COMPLIANT',
            'PARTIALLY_COMPLIANT',
            'NON_COMPLIANT',
            'NOT_ASSESSED',
            'NOT_APPLICABLE'
        )),
    finding TEXT,
    assessed_by TEXT,
    assessment_date TEXT NOT NULL,
    FOREIGN KEY(control_id) REFERENCES controls(control_id)
);

-- 5. Les preuves d'audit
CREATE TABLE IF NOT EXISTS evidences (
    evidence_id INTEGER PRIMARY KEY AUTOINCREMENT,
    assessment_id INTEGER NOT NULL,
    description TEXT NOT NULL,
    file_reference TEXT,
    collection_date TEXT,
    FOREIGN KEY(assessment_id)
        REFERENCES assessments(assessment_id)
        ON DELETE CASCADE
);

-- 6. Les risques identifies
CREATE TABLE IF NOT EXISTS risks (
    risk_id INTEGER PRIMARY KEY AUTOINCREMENT,
    assessment_id INTEGER NOT NULL,
    description TEXT NOT NULL,
    likelihood INTEGER NOT NULL CHECK(likelihood BETWEEN 1 AND 5),
    impact INTEGER NOT NULL CHECK(impact BETWEEN 1 AND 5),
    FOREIGN KEY(assessment_id)
        REFERENCES assessments(assessment_id)
        ON DELETE CASCADE
);

-- 7. Les actions correctives
CREATE TABLE IF NOT EXISTS remediation_actions (
    action_id INTEGER PRIMARY KEY AUTOINCREMENT,
    risk_id INTEGER NOT NULL,
    description TEXT NOT NULL,
    owner TEXT,
    due_date TEXT,
    status TEXT NOT NULL DEFAULT 'OPEN'
        CHECK(status IN ('OPEN', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED')),
    FOREIGN KEY(risk_id)
        REFERENCES risks(risk_id)
        ON DELETE CASCADE
);

-- Index pour accelerer les recherches
CREATE INDEX IF NOT EXISTS idx_mappings_control
ON mappings(control_id);

CREATE INDEX IF NOT EXISTS idx_mappings_framework
ON mappings(framework_id);

CREATE INDEX IF NOT EXISTS idx_assessments_control
ON assessments(control_id);

CREATE INDEX IF NOT EXISTS idx_assessments_organization
ON assessments(organization);
