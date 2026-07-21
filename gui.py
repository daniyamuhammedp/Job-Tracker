"""
gui.py
Tkinter GUI for the Job Application Tracker.
Main window has buttons; each action opens its own popup (Toplevel) window.
Reuses the same models.py / queries.py logic as cli.py.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from db import create_tables
from models import Company, Application, InterviewRound
import queries


# ---------- POPUP: Add Company ----------
def open_add_company():
    win = tk.Toplevel(root)
    win.title("Add Company")
    win.geometry("300x150")

    tk.Label(win, text="Company Name").pack(pady=(10, 0))
    name_entry = tk.Entry(win, width=30)
    name_entry.pack()

    tk.Label(win, text="Industry (optional)").pack(pady=(10, 0))
    industry_entry = tk.Entry(win, width=30)
    industry_entry.pack()

    def submit():
        name = name_entry.get().strip()
        industry = industry_entry.get().strip() or None
        if not name:
            messagebox.showerror("Error", "Company name is required.")
            return
        company_id = Company.add(name, industry)
        messagebox.showinfo("Success", f"Added '{name}' with id {company_id}.")
        win.destroy()

    tk.Button(win, text="Add", command=submit).pack(pady=15)


# ---------- POPUP: Add Application ----------
def open_add_application():
    companies = Company.get_all()
    if not companies:
        messagebox.showwarning("No companies", "Add a company first.")
        return

    win = tk.Toplevel(root)
    win.title("Add Application")
    win.geometry("320x260")

    tk.Label(win, text="Company").pack(pady=(10, 0))
    company_var = tk.StringVar()
    company_map = {f"{c.id}: {c.name}": c.id for c in companies}
    company_dropdown = ttk.Combobox(win, textvariable=company_var, values=list(company_map.keys()), state="readonly", width=30)
    company_dropdown.pack()

    tk.Label(win, text="Role").pack(pady=(10, 0))
    role_entry = tk.Entry(win, width=30)
    role_entry.pack()

    tk.Label(win, text="Source (optional)").pack(pady=(10, 0))
    source_entry = tk.Entry(win, width=30)
    source_entry.pack()

    tk.Label(win, text="Applied Date (YYYY-MM-DD, blank = today)").pack(pady=(10, 0))
    date_entry = tk.Entry(win, width=30)
    date_entry.pack()

    def submit():
        if not company_var.get():
            messagebox.showerror("Error", "Select a company.")
            return
        role = role_entry.get().strip()
        if not role:
            messagebox.showerror("Error", "Role is required.")
            return
        company_id = company_map[company_var.get()]
        source = source_entry.get().strip() or None
        applied_date = date_entry.get().strip() or None
        Application.add(company_id, role, applied_date, source)
        messagebox.showinfo("Success", f"Application for '{role}' added.")
        win.destroy()

    tk.Button(win, text="Add", command=submit).pack(pady=15)


# ---------- POPUP: Add Interview Round ----------
def open_add_round():
    apps = Application.get_all()
    if not apps:
        messagebox.showwarning("No applications", "Add an application first.")
        return

    win = tk.Toplevel(root)
    win.title("Add Interview Round")
    win.geometry("320x280")

    tk.Label(win, text="Application").pack(pady=(10, 0))
    app_var = tk.StringVar()
    app_map = {f"{a.id}: {a.role}": a.id for a in apps}
    app_dropdown = ttk.Combobox(win, textvariable=app_var, values=list(app_map.keys()), state="readonly", width=30)
    app_dropdown.pack()

    tk.Label(win, text="Round Name (e.g. HR screen)").pack(pady=(10, 0))
    round_entry = tk.Entry(win, width=30)
    round_entry.pack()

    tk.Label(win, text="Round Date (YYYY-MM-DD, blank = today)").pack(pady=(10, 0))
    date_entry = tk.Entry(win, width=30)
    date_entry.pack()

    tk.Label(win, text="Outcome").pack(pady=(10, 0))
    outcome_var = tk.StringVar(value="pending")
    outcome_dropdown = ttk.Combobox(win, textvariable=outcome_var, values=["pending", "passed", "failed"], state="readonly", width=27)
    outcome_dropdown.pack()

    def submit():
        if not app_var.get():
            messagebox.showerror("Error", "Select an application.")
            return
        round_name = round_entry.get().strip()
        if not round_name:
            messagebox.showerror("Error", "Round name is required.")
            return
        app_id = app_map[app_var.get()]
        round_date = date_entry.get().strip() or None
        InterviewRound.add(app_id, round_name, round_date, outcome_var.get())
        messagebox.showinfo("Success", f"Round '{round_name}' added.")
        win.destroy()

    tk.Button(win, text="Add", command=submit).pack(pady=15)


# ---------- POPUP: Update Status ----------
def open_update_status():
    apps = Application.get_all()
    if not apps:
        messagebox.showwarning("No applications", "Add an application first.")
        return

    win = tk.Toplevel(root)
    win.title("Update Application Status")
    win.geometry("320x180")

    tk.Label(win, text="Application").pack(pady=(10, 0))
    app_var = tk.StringVar()
    app_map = {f"{a.id}: {a.role} ({a.status})": a for a in apps}
    app_dropdown = ttk.Combobox(win, textvariable=app_var, values=list(app_map.keys()), state="readonly", width=35)
    app_dropdown.pack()

    tk.Label(win, text="New Status").pack(pady=(10, 0))
    status_var = tk.StringVar()
    status_dropdown = ttk.Combobox(win, textvariable=status_var,
                                    values=["applied", "interviewing", "offer", "rejected", "ghosted"],
                                    state="readonly", width=27)
    status_dropdown.pack()

    def submit():
        if not app_var.get() or not status_var.get():
            messagebox.showerror("Error", "Select both application and status.")
            return
        app_obj = app_map[app_var.get()]
        app_obj.update_status(status_var.get())
        messagebox.showinfo("Success", f"Status updated to '{status_var.get()}'.")
        win.destroy()

    tk.Button(win, text="Update", command=submit).pack(pady=15)


# ---------- POPUP: generic table viewer (used by pipeline, stale, rejections, etc.) ----------
def open_table_popup(title, columns, rows):
    win = tk.Toplevel(root)
    win.title(title)
    win.geometry("650x350")

    tree = ttk.Treeview(win, columns=columns, show="headings")
    for col in columns:
        tree.heading(col, text=col.replace("_", " ").title())
        tree.column(col, width=120)
    tree.pack(fill="both", expand=True, padx=10, pady=10)

    if not rows:
        tk.Label(win, text="No data found.").pack(pady=10)
    else:
        for row in rows:
            tree.insert("", "end", values=row)


def open_full_pipeline():
    rows = queries.full_pipeline()
    open_table_popup("Full Pipeline", ("company", "role", "status", "applied", "rounds"), rows)


def open_stale():
    rows = queries.stale_applications()
    open_table_popup("Stale Applications (14+ days)", ("company", "role", "applied", "days_pending"), rows)


def open_rejections():
    rows = queries.companies_with_multiple_rejections()
    open_table_popup("Companies with 2+ Rejections", ("company", "rejected_rounds"), rows)


def open_status_summary():
    rows = queries.status_summary()
    open_table_popup("Status Summary", ("status", "total"), rows)


# ---------- POPUP: Search by company ----------
def open_search():
    win = tk.Toplevel(root)
    win.title("Search by Company")
    win.geometry("300x120")

    tk.Label(win, text="Pattern (use % as wildcard, e.g. Tech%)").pack(pady=(10, 0))
    pattern_entry = tk.Entry(win, width=30)
    pattern_entry.pack()

    def submit():
        pattern = pattern_entry.get().strip()
        rows = queries.search_by_company_name(pattern)
        win.destroy()
        open_table_popup(f"Search: {pattern}", ("company", "role", "status", "applied"), rows)

    tk.Button(win, text="Search", command=submit).pack(pady=15)


# ---------- MAIN WINDOW ----------
root = tk.Tk()
root.title("Job Application Tracker")
root.geometry("320x420")

tk.Label(root, text="Job Application Tracker", font=("Arial", 14, "bold")).pack(pady=15)

buttons = [
    ("Add Company", open_add_company),
    ("Add Application", open_add_application),
    ("Add Interview Round", open_add_round),
    ("Update Status", open_update_status),
    ("View Full Pipeline", open_full_pipeline),
    ("View Stale Applications", open_stale),
    ("View 2+ Rejections", open_rejections),
    ("Search by Company", open_search),
    ("Status Summary", open_status_summary),
]

for label, command in buttons:
    tk.Button(root, text=label, width=28, command=command).pack(pady=4)

if __name__ == "__main__":
    create_tables()
    root.mainloop()