"""
models.py
OOP layer for the Job Application Tracker.
Wraps raw database rows into objects with behavior (encapsulation).
"""

from datetime import date, datetime
from db import run_query


class Company:
    def __init__(self, id, name, industry=None):
        self.id = id
        self.name = name
        self.industry = industry

    def __str__(self):
        return f"{self.name} ({self.industry or 'N/A'})"

    @staticmethod
    def add(name, industry=None):
        """Insert a new company and return its new id."""
        query = "INSERT INTO companies (name, industry) VALUES (%s, %s)"
        run_query(query, (name, industry))

        # fetch the id we just created
        result = run_query(
            "SELECT id FROM companies WHERE name = %s ORDER BY id DESC LIMIT 1",
            (name,),
            fetch=True
        )
        return result[0][0] if result else None

    @staticmethod
    def get_all():
        rows = run_query("SELECT id, name, industry FROM companies", fetch=True)
        return [Company(*row) for row in rows] if rows else []

    @staticmethod
    def delete(company_id):
        """
        Deletes a company AND everything linked to it:
        interview_rounds -> applications -> company (children first, parent last).
        """
        # 1. find all applications for this company
        apps = run_query(
            "SELECT id FROM applications WHERE company_id = %s",
            (company_id,), fetch=True
        )
        app_ids = [row[0] for row in apps] if apps else []

        # 2. delete interview_rounds for each of those applications
        for app_id in app_ids:
            run_query("DELETE FROM interview_rounds WHERE application_id = %s", (app_id,))

        # 3. delete the applications themselves
        run_query("DELETE FROM applications WHERE company_id = %s", (company_id,))

        # 4. finally delete the company
        run_query("DELETE FROM companies WHERE id = %s", (company_id,))
        print(f"Company id {company_id} and all related data deleted.")


class Application:
    def __init__(self, id, company_id, role, applied_date,
                 source=None, status="applied", last_updated=None):
        # encapsulated attributes - accessed/changed through methods, not directly edited elsewhere
        self.id = id
        self.company_id = company_id
        self.role = role
        self.applied_date = applied_date
        self.source = source
        self.status = status
        self.last_updated = last_updated

    def __str__(self):
        return f"[{self.id}] {self.role} — status: {self.status} (applied {self.applied_date})"

    def days_since_applied(self):
        """Returns how many days it's been since this application was submitted."""
        if isinstance(self.applied_date, str):
            applied = datetime.strptime(self.applied_date, "%Y-%m-%d").date()
        else:
            applied = self.applied_date
        return (date.today() - applied).days

    def is_stale(self, threshold_days=14):
        """True if still 'applied' status and no response in threshold_days."""
        return self.status == "applied" and self.days_since_applied() > threshold_days

    def update_status(self, new_status):
        """Updates status in the database and refreshes last_updated."""
        query = """
            UPDATE applications
            SET status = %s, last_updated = %s
            WHERE id = %s
        """
        today = date.today().isoformat()
        run_query(query, (new_status, today, self.id))
        self.status = new_status
        self.last_updated = today
        print(f"Application #{self.id} status updated to '{new_status}'.")

    @staticmethod
    def add(company_id, role, applied_date=None, source=None):
        """Insert a new application."""
        applied_date = applied_date or date.today().isoformat()
        query = """
            INSERT INTO applications (company_id, role, applied_date, source, status, last_updated)
            VALUES (%s, %s, %s, %s, 'applied', %s)
        """
        run_query(query, (company_id, role, applied_date, source, applied_date))
        print(f"Application for '{role}' added.")

    @staticmethod
    def get_all():
        rows = run_query(
            "SELECT id, company_id, role, applied_date, source, status, last_updated FROM applications",
            fetch=True
        )
        return [Application(*row) for row in rows] if rows else []

    @staticmethod
    def get_stale(threshold_days=14):
        """Uses HAVING to find applications with no update beyond threshold_days."""
        query = """
            SELECT id, company_id, role, applied_date, source, status, last_updated
            FROM applications
            WHERE status = 'applied'
            GROUP BY id
            HAVING DATEDIFF(CURDATE(), applied_date) > %s
        """
        rows = run_query(query, (threshold_days,), fetch=True)
        return [Application(*row) for row in rows] if rows else []

    @staticmethod
    def delete(application_id):
        """
        Deletes an application AND its interview rounds (child first, parent second).
        """
        run_query("DELETE FROM interview_rounds WHERE application_id = %s", (application_id,))
        run_query("DELETE FROM applications WHERE id = %s", (application_id,))
        print(f"Application id {application_id} and its interview rounds deleted.")


class InterviewRound:
    def __init__(self, id, application_id, round_name, round_date, outcome="pending"):
        self.id = id
        self.application_id = application_id
        self.round_name = round_name
        self.round_date = round_date
        self.outcome = outcome

    def __str__(self):
        return f"{self.round_name} on {self.round_date} — {self.outcome}"

    @staticmethod
    def add(application_id, round_name, round_date=None, outcome="pending"):
        round_date = round_date or date.today().isoformat()
        query = """
            INSERT INTO interview_rounds (application_id, round_name, round_date, outcome)
            VALUES (%s, %s, %s, %s)
        """
        run_query(query, (application_id, round_name, round_date, outcome))
        print(f"Interview round '{round_name}' added.")

    @staticmethod
    def get_for_application(application_id):
        rows = run_query(
            "SELECT id, application_id, round_name, round_date, outcome FROM interview_rounds WHERE application_id = %s",
            (application_id,),
            fetch=True
        )
        return [InterviewRound(*row) for row in rows] if rows else []