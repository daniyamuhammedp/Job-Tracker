"""
cli.py
Menu-driven command line interface for the Job Application Tracker.
Ties together db.py, models.py, and queries.py.
"""

from db import create_tables
from models import Company, Application, InterviewRound
import queries


def print_menu():
    print("\n===== JOB APPLICATION TRACKER =====")
    print("1. Add company")
    print("2. Add application")
    print("3. Add interview round")
    print("4. Update application status")
    print("5. View full pipeline")
    print("6. View stale applications (no response in 14+ days)")
    print("7. View companies with 2+ rejections")
    print("8. Search applications by company name")
    print("9. Filter applications by status")
    print("10. View applications in a date range")
    print("11. View status summary")
    print("12. Delete a company")
    print("13. Delete an application")
    print("0. Exit")


def add_company():
    name = input("Company name: ").strip()
    industry = input("Industry (optional): ").strip() or None
    company_id = Company.add(name, industry)
    print(f"Added company '{name}' with id {company_id}.")


def add_application():
    companies = Company.get_all()
    if not companies:
        print("No companies yet. Add a company first.")
        return

    print("\nAvailable companies:")
    for c in companies:
        print(f"  {c.id}: {c.name}")

    company_id = input("Company id: ").strip()
    role = input("Role applied for: ").strip()
    source = input("Source (LinkedIn, referral, etc. - optional): ").strip() or None
    applied_date = input("Applied date (YYYY-MM-DD, leave blank for today): ").strip() or None

    Application.add(company_id, role, applied_date, source)


def add_interview_round():
    app_id = input("Application id: ").strip()
    round_name = input("Round name (e.g. HR screen, technical): ").strip()
    round_date = input("Round date (YYYY-MM-DD, leave blank for today): ").strip() or None
    outcome = input("Outcome (pending/passed/failed, default pending): ").strip() or "pending"

    InterviewRound.add(app_id, round_name, round_date, outcome)


def update_status():
    apps = Application.get_all()
    if not apps:
        print("No applications yet.")
        return

    for a in apps:
        print(f"  {a}")

    app_id = input("Application id to update: ").strip()
    new_status = input("New status (applied/interviewing/offer/rejected/ghosted): ").strip()

    match = next((a for a in apps if str(a.id) == app_id), None)
    if match:
        match.update_status(new_status)
    else:
        print("Application not found.")


def delete_company():
    companies = Company.get_all()
    if not companies:
        print("No companies yet.")
        return

    for c in companies:
        print(f"  {c.id}: {c.name}")

    company_id = input("Company id to delete: ").strip()
    confirm = input(f"This will also delete ALL its applications and interview rounds. Type 'yes' to confirm: ").strip().lower()
    if confirm == "yes":
        Company.delete(company_id)
    else:
        print("Cancelled.")


def delete_application():
    apps = Application.get_all()
    if not apps:
        print("No applications yet.")
        return

    for a in apps:
        print(f"  {a}")

    app_id = input("Application id to delete: ").strip()
    confirm = input("This will also delete its interview rounds. Type 'yes' to confirm: ").strip().lower()
    if confirm == "yes":
        Application.delete(app_id)
    else:
        print("Cancelled.")


def view_full_pipeline():
    rows = queries.full_pipeline()
    if not rows:
        print("No applications yet.")
        return
    print(f"\n{'Company':<20}{'Role':<25}{'Status':<15}{'Applied':<12}{'Rounds'}")
    print("-" * 85)
    for company, role, status, applied_date, rounds in rows:
        print(f"{company:<20}{role:<25}{status:<15}{str(applied_date):<12}{rounds}")


def view_stale():
    rows = queries.stale_applications()
    if not rows:
        print("No stale applications. Nice.")
        return
    print(f"\n{'Company':<20}{'Role':<25}{'Applied':<12}{'Days pending'}")
    print("-" * 70)
    for company, role, applied_date, days_pending in rows:
        print(f"{company:<20}{role:<25}{str(applied_date):<12}{days_pending}")


def view_rejections():
    rows = queries.companies_with_multiple_rejections()
    if not rows:
        print("No companies with 2+ rejections.")
        return
    for company, rejected_rounds in rows:
        print(f"{company}: {rejected_rounds} rejected rounds")


def search_company():
    pattern = input("Search pattern (use % as wildcard, e.g. Tech%): ").strip()
    rows = queries.search_by_company_name(pattern)
    if not rows:
        print("No matches.")
        return
    for name, role, status, applied_date in rows:
        print(f"{name} — {role} — {status} — {applied_date}")


def filter_status():
    statuses_input = input("Statuses to filter by, comma separated (e.g. interviewing,offer): ").strip()
    statuses = [s.strip() for s in statuses_input.split(",")]
    rows = queries.filter_by_status(statuses)
    if not rows:
        print("No matches.")
        return
    for name, role, status, applied_date in rows:
        print(f"{name} — {role} — {status} — {applied_date}")


def date_range():
    start = input("Start date (YYYY-MM-DD): ").strip()
    end = input("End date (YYYY-MM-DD): ").strip()
    rows = queries.applications_in_date_range(start, end)
    if not rows:
        print("No applications in that range.")
        return
    for name, role, applied_date in rows:
        print(f"{name} — {role} — {applied_date}")


def status_summary():
    rows = queries.status_summary()
    if not rows:
        print("No data yet.")
        return
    for status, total in rows:
        print(f"{status}: {total}")


def main():
    create_tables()  # safe to call every time, only creates if missing

    actions = {
        "1": add_company,
        "2": add_application,
        "3": add_interview_round,
        "4": update_status,
        "5": view_full_pipeline,
        "6": view_stale,
        "7": view_rejections,
        "8": search_company,
        "9": filter_status,
        "10": date_range,
        "11": status_summary,
        "12": delete_company,
        "13": delete_application,
    }

    while True:
        print_menu()
        choice = input("Choose an option: ").strip()

        if choice == "0":
            print("Goodbye!")
            break

        action = actions.get(choice)
        if action:
            action()
        else:
            print("Invalid choice, try again.")


if __name__ == "__main__":
    main()