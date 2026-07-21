"""
queries.py
Reporting layer for the Job Application Tracker.
This is where JOINs, GROUP BY, HAVING, LIKE, IN, and BETWEEN all come together.
"""

from db import run_query


def full_pipeline():
    """
    Full view: every application with its company name and count of interview rounds.
    Uses LEFT JOIN so applications with ZERO interview rounds still show up
    (INNER JOIN would silently drop them).
    """
    query = """
        SELECT
            c.name AS company_name,
            a.role,
            a.status,
            a.applied_date,
            COUNT(ir.id) AS rounds_completed
        FROM applications a
        INNER JOIN companies c ON a.company_id = c.id
        LEFT JOIN interview_rounds ir ON ir.application_id = a.id
        GROUP BY a.id, c.name, a.role, a.status, a.applied_date
        ORDER BY a.applied_date DESC
    """
    return run_query(query, fetch=True)


def stale_applications(threshold_days=14):
    """
    Applications still 'applied' with no movement past threshold_days.
    Classic GROUP BY + HAVING pattern from your notes.
    """
    query = """
        SELECT
            c.name AS company_name,
            a.role,
            a.applied_date,
            DATEDIFF(CURDATE(), a.applied_date) AS days_pending
        FROM applications a
        INNER JOIN companies c ON a.company_id = c.id
        WHERE a.status = 'applied'
        GROUP BY a.id, c.name, a.role, a.applied_date
        HAVING days_pending > %s
        ORDER BY days_pending DESC
    """
    return run_query(query, (threshold_days,), fetch=True)


def companies_with_multiple_rejections(min_rejections=2):
    """
    Companies where 2+ interview rounds ended in 'failed' outcome.
    Shows COUNT() + GROUP BY + HAVING together.
    """
    query = """
        SELECT
            c.name AS company_name,
            COUNT(ir.id) AS rejected_rounds
        FROM interview_rounds ir
        INNER JOIN applications a ON ir.application_id = a.id
        INNER JOIN companies c ON a.company_id = c.id
        WHERE ir.outcome = 'failed'
        GROUP BY c.id, c.name
        HAVING rejected_rounds >= %s
    """
    return run_query(query, (min_rejections,), fetch=True)


def search_by_company_name(pattern):
    """
    Search applications where company name matches a LIKE pattern.
    e.g. pattern='Tech%' finds companies starting with 'Tech'.
    """
    query = """
        SELECT c.name, a.role, a.status, a.applied_date
        FROM applications a
        INNER JOIN companies c ON a.company_id = c.id
        WHERE c.name LIKE %s
        ORDER BY a.applied_date DESC
    """
    return run_query(query, (pattern,), fetch=True)


def filter_by_status(statuses):
    """
    Filter applications by a list of statuses using IN.
    e.g. filter_by_status(['interviewing', 'offer'])
    """
    placeholders = ", ".join(["%s"] * len(statuses))
    query = f"""
        SELECT c.name, a.role, a.status, a.applied_date
        FROM applications a
        INNER JOIN companies c ON a.company_id = c.id
        WHERE a.status IN ({placeholders})
        ORDER BY a.applied_date DESC
    """
    return run_query(query, tuple(statuses), fetch=True)


def applications_in_date_range(start_date, end_date):
    """
    Applications applied between two dates (inclusive), using BETWEEN.
    Dates as 'YYYY-MM-DD' strings.
    """
    query = """
        SELECT c.name, a.role, a.applied_date
        FROM applications a
        INNER JOIN companies c ON a.company_id = c.id
        WHERE a.applied_date BETWEEN %s AND %s
        ORDER BY a.applied_date
    """
    return run_query(query, (start_date, end_date), fetch=True)


def status_summary():
    """
    Count of applications per status. Simple GROUP BY + COUNT.
    """
    query = """
        SELECT status, COUNT(*) AS total
        FROM applications
        GROUP BY status
    """
    return run_query(query, fetch=True)