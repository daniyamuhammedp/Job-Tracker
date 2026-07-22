"""
dashboard.py
A professional, sidebar-navigated Tkinter dashboard for the Job Application Tracker.
One main window: dark sidebar for navigation, light content area with cards.
Reuses the same models.py / queries.py logic as cli.py and gui.py.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from db import create_tables
from models import Company, Application, InterviewRound
import queries


# ==================================================
# COLOR PALETTE & FONTS
# ==================================================
COLOR_SIDEBAR = "#1F2A44"
COLOR_SIDEBAR_ACTIVE = "#2E3B5E"
COLOR_BG = "#F4F6FA"
COLOR_CARD = "#FFFFFF"
COLOR_ACCENT = "#4C6FFF"
COLOR_TEXT = "#1F2A44"
COLOR_MUTED = "#8A94A6"
COLOR_BORDER = "#E3E7EF"

STATUS_COLORS = {
    "applied": "#8A94A6",
    "interviewing": "#F5A623",
    "offer": "#2ECC71",
    "rejected": "#E74C3C",
    "ghosted": "#B0B4BC",
}

FONT_TITLE = ("Segoe UI", 18, "bold")
FONT_SUBTITLE = ("Segoe UI", 10)
FONT_SECTION = ("Segoe UI", 12, "bold")
FONT_LABEL = ("Segoe UI", 9)
FONT_NAV = ("Segoe UI", 11)
FONT_BODY = ("Segoe UI", 9)


# ==================================================
# ROOT WINDOW
# ==================================================
root = tk.Tk()
root.title("Job Application Tracker")
root.geometry("1080x650")
root.configure(bg=COLOR_BG)
root.minsize(900, 560)

style = ttk.Style()
style.theme_use("clam")

style.configure("Treeview", rowheight=28, font=FONT_BODY, background=COLOR_CARD,
                fieldbackground=COLOR_CARD, borderwidth=0)
style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                background="#EEF1F8", foreground=COLOR_TEXT, relief="flat")
style.map("Treeview", background=[("selected", COLOR_ACCENT)], foreground=[("selected", "white")])

style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), foreground="white",
                background=COLOR_ACCENT, borderwidth=0, padding=8)
style.map("Accent.TButton", background=[("active", "#3A5CE0")])

style.configure("Ghost.TButton", font=("Segoe UI", 10), foreground=COLOR_TEXT,
                background=COLOR_CARD, borderwidth=1, padding=8)

style.configure("Danger.TButton", font=("Segoe UI", 10, "bold"), foreground="white",
                background="#E74C3C", borderwidth=0, padding=8)
style.map("Danger.TButton", background=[("active", "#C0392B")])

style.configure("TCombobox", padding=5)


# ==================================================
# LAYOUT SHELL: sidebar + content area
# ==================================================
sidebar = tk.Frame(root, bg=COLOR_SIDEBAR, width=220)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

content = tk.Frame(root, bg=COLOR_BG)
content.pack(side="right", fill="both", expand=True)

tk.Label(sidebar, text="🗂  Job Tracker", font=("Segoe UI", 15, "bold"),
         bg=COLOR_SIDEBAR, fg="white").pack(pady=(28, 4), padx=20, anchor="w")
tk.Label(sidebar, text="Application pipeline manager", font=("Segoe UI", 8),
         bg=COLOR_SIDEBAR, fg="#9AA5C0").pack(padx=20, anchor="w", pady=(0, 30))

frames = {}
nav_buttons = {}


def show_frame(name):
    for frame in frames.values():
        frame.pack_forget()
    frames[name].pack(fill="both", expand=True)
    for n, btn in nav_buttons.items():
        btn.configure(bg=COLOR_SIDEBAR_ACTIVE if n == name else COLOR_SIDEBAR)


def add_nav_button(name, label, icon):
    btn = tk.Label(sidebar, text=f"  {icon}  {label}", font=FONT_NAV, bg=COLOR_SIDEBAR,
                    fg="white", anchor="w", padx=10, pady=10, cursor="hand2")
    btn.pack(fill="x", padx=10, pady=2)
    btn.bind("<Button-1>", lambda e: show_frame(name))
    btn.bind("<Enter>", lambda e: btn.configure(bg=COLOR_SIDEBAR_ACTIVE))
    btn.bind("<Leave>", lambda e: btn.configure(bg=COLOR_SIDEBAR_ACTIVE if name == current_frame[0] else COLOR_SIDEBAR))
    nav_buttons[name] = btn


current_frame = [None]
_original_show = show_frame
def show_frame(name):  # noqa: F811
    current_frame[0] = name
    _original_show(name)


def card(parent, **kwargs):
    """A white rounded-looking panel on the light background."""
    f = tk.Frame(parent, bg=COLOR_CARD, highlightbackground=COLOR_BORDER,
                 highlightthickness=1, **kwargs)
    return f


def page_header(parent, title, subtitle):
    header = tk.Frame(parent, bg=COLOR_BG)
    header.pack(fill="x", padx=30, pady=(25, 15))
    tk.Label(header, text=title, font=FONT_TITLE, bg=COLOR_BG, fg=COLOR_TEXT).pack(anchor="w")
    tk.Label(header, text=subtitle, font=FONT_SUBTITLE, bg=COLOR_BG, fg=COLOR_MUTED).pack(anchor="w")
    return header


def labeled_entry(parent, label_text, width=28):
    tk.Label(parent, text=label_text, font=FONT_LABEL, bg=COLOR_CARD, fg=COLOR_TEXT).pack(anchor="w", pady=(10, 2))
    entry = tk.Entry(parent, width=width, font=FONT_BODY, relief="solid", bd=1,
                      highlightthickness=1, highlightbackground=COLOR_BORDER, highlightcolor=COLOR_ACCENT)
    entry.pack(anchor="w", ipady=4)
    return entry


def labeled_combo(parent, label_text, values=None, width=26):
    tk.Label(parent, text=label_text, font=FONT_LABEL, bg=COLOR_CARD, fg=COLOR_TEXT).pack(anchor="w", pady=(10, 2))
    var = tk.StringVar()
    combo = ttk.Combobox(parent, textvariable=var, values=values or [], state="readonly", width=width)
    combo.pack(anchor="w")
    return var, combo


# ==================================================
# PAGE: Overview / Pipeline
# ==================================================
overview_frame = tk.Frame(content, bg=COLOR_BG)
frames["overview"] = overview_frame

page_header(overview_frame, "Pipeline Overview", "Every application, joined with its company and interview progress")

overview_card = card(overview_frame)
overview_card.pack(fill="both", expand=True, padx=30, pady=(0, 25))

toolbar = tk.Frame(overview_card, bg=COLOR_CARD)
toolbar.pack(fill="x", padx=20, pady=15)
tk.Label(toolbar, text="Full Pipeline", font=FONT_SECTION, bg=COLOR_CARD, fg=COLOR_TEXT).pack(side="left")

pipeline_tree = ttk.Treeview(overview_card, columns=("company", "role", "status", "applied", "rounds"),
                              show="headings")
for col, label, w in [("company", "Company", 180), ("role", "Role", 220),
                       ("status", "Status", 130), ("applied", "Applied", 110), ("rounds", "Rounds", 80)]:
    pipeline_tree.heading(col, text=label)
    pipeline_tree.column(col, width=w, anchor="w")
pipeline_tree.pack(fill="both", expand=True, padx=20, pady=(0, 20))

for status, color in STATUS_COLORS.items():
    pipeline_tree.tag_configure(status, foreground=color)

def refresh_pipeline():
    pipeline_tree.delete(*pipeline_tree.get_children())
    rows = queries.full_pipeline() or []
    for row in rows:
        status = row[2]
        pipeline_tree.insert("", "end", values=row, tags=(status,))

ttk.Button(toolbar, text="⟳ Refresh", style="Ghost.TButton", command=refresh_pipeline).pack(side="right")


# ==================================================
# PAGE: Add Data
# ==================================================
add_frame = tk.Frame(content, bg=COLOR_BG)
frames["add"] = add_frame

page_header(add_frame, "Add Data", "Register new companies, applications, and interview rounds")

add_cards_row = tk.Frame(add_frame, bg=COLOR_BG)
add_cards_row.pack(fill="both", expand=True, padx=30, pady=(0, 25))
add_cards_row.columnconfigure((0, 1, 2), weight=1)

# --- Add Company card ---
company_card = card(add_cards_row)
company_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
inner1 = tk.Frame(company_card, bg=COLOR_CARD, padx=20, pady=15)
inner1.pack(fill="both", expand=True)
tk.Label(inner1, text="Company", font=FONT_SECTION, bg=COLOR_CARD, fg=COLOR_TEXT).pack(anchor="w")
company_name_entry = labeled_entry(inner1, "Name")
company_industry_entry = labeled_entry(inner1, "Industry")

def submit_company():
    name = company_name_entry.get().strip()
    if not name:
        messagebox.showerror("Error", "Company name required.")
        return
    Company.add(name, company_industry_entry.get().strip() or None)
    company_name_entry.delete(0, tk.END)
    company_industry_entry.delete(0, tk.END)
    refresh_all_dropdowns()
    messagebox.showinfo("Success", f"Added '{name}'.")

ttk.Button(inner1, text="Add Company", style="Accent.TButton", command=submit_company).pack(anchor="w", pady=(18, 0))

# --- Add Application card ---
app_card = card(add_cards_row)
app_card.grid(row=0, column=1, sticky="nsew", padx=10)
inner2 = tk.Frame(app_card, bg=COLOR_CARD, padx=20, pady=15)
inner2.pack(fill="both", expand=True)
tk.Label(inner2, text="Application", font=FONT_SECTION, bg=COLOR_CARD, fg=COLOR_TEXT).pack(anchor="w")
app_company_var, app_company_dropdown = labeled_combo(inner2, "Company")
app_role_entry = labeled_entry(inner2, "Role")
app_source_entry = labeled_entry(inner2, "Source")
app_date_entry = labeled_entry(inner2, "Applied Date (blank = today)")

def submit_application():
    if not app_company_var.get():
        messagebox.showerror("Error", "Select a company.")
        return
    role = app_role_entry.get().strip()
    if not role:
        messagebox.showerror("Error", "Role is required.")
        return
    company_id = company_map[app_company_var.get()]
    Application.add(company_id, role, app_date_entry.get().strip() or None, app_source_entry.get().strip() or None)
    app_role_entry.delete(0, tk.END)
    app_source_entry.delete(0, tk.END)
    app_date_entry.delete(0, tk.END)
    refresh_all_dropdowns()
    messagebox.showinfo("Success", f"Application for '{role}' added.")

ttk.Button(inner2, text="Add Application", style="Accent.TButton", command=submit_application).pack(anchor="w", pady=(18, 0))

# --- Add Round card ---
round_card = card(add_cards_row)
round_card.grid(row=0, column=2, sticky="nsew", padx=(10, 0))
inner3 = tk.Frame(round_card, bg=COLOR_CARD, padx=20, pady=15)
inner3.pack(fill="both", expand=True)
tk.Label(inner3, text="Interview Round", font=FONT_SECTION, bg=COLOR_CARD, fg=COLOR_TEXT).pack(anchor="w")
round_app_var, round_app_dropdown = labeled_combo(inner3, "Application")
round_name_entry = labeled_entry(inner3, "Round Name")
round_date_entry = labeled_entry(inner3, "Round Date (blank = today)")
round_outcome_var, round_outcome_dropdown = labeled_combo(inner3, "Outcome", values=["pending", "passed", "failed"])
round_outcome_var.set("pending")

def submit_round():
    if not round_app_var.get():
        messagebox.showerror("Error", "Select an application.")
        return
    round_name = round_name_entry.get().strip()
    if not round_name:
        messagebox.showerror("Error", "Round name is required.")
        return
    app_id = application_map[round_app_var.get()]
    InterviewRound.add(app_id, round_name, round_date_entry.get().strip() or None, round_outcome_var.get())
    round_name_entry.delete(0, tk.END)
    round_date_entry.delete(0, tk.END)
    messagebox.showinfo("Success", f"Round '{round_name}' added.")

ttk.Button(inner3, text="Add Round", style="Accent.TButton", command=submit_round).pack(anchor="w", pady=(18, 0))


# ==================================================
# PAGE: Manage
# ==================================================
manage_frame = tk.Frame(content, bg=COLOR_BG)
frames["manage"] = manage_frame

page_header(manage_frame, "Manage", "Update application status, or remove records")

manage_row = tk.Frame(manage_frame, bg=COLOR_BG)
manage_row.pack(fill="both", expand=True, padx=30, pady=(0, 25))
manage_row.columnconfigure((0, 1), weight=1)

# --- Update status card ---
update_card = card(manage_row)
update_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
inner4 = tk.Frame(update_card, bg=COLOR_CARD, padx=20, pady=15)
inner4.pack(fill="both", expand=True)
tk.Label(inner4, text="Update Status", font=FONT_SECTION, bg=COLOR_CARD, fg=COLOR_TEXT).pack(anchor="w")
update_app_var, update_app_dropdown = labeled_combo(inner4, "Application", width=32)
update_status_var, update_status_dropdown = labeled_combo(
    inner4, "New Status", values=["applied", "interviewing", "offer", "rejected", "ghosted"], width=32)

def submit_update():
    if not update_app_var.get() or not update_status_var.get():
        messagebox.showerror("Error", "Select both application and status.")
        return
    app_obj = application_obj_map[update_app_var.get()]
    app_obj.update_status(update_status_var.get())
    refresh_all_dropdowns()
    messagebox.showinfo("Success", f"Status updated to '{update_status_var.get()}'.")

ttk.Button(inner4, text="Update Status", style="Accent.TButton", command=submit_update).pack(anchor="w", pady=(18, 0))

# --- Delete card ---
delete_card = card(manage_row)
delete_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
inner5 = tk.Frame(delete_card, bg=COLOR_CARD, padx=20, pady=15)
inner5.pack(fill="both", expand=True)
tk.Label(inner5, text="Delete Records", font=FONT_SECTION, bg=COLOR_CARD, fg="#E74C3C").pack(anchor="w")

delete_company_var, delete_company_dropdown = labeled_combo(inner5, "Delete Company", width=32)

def submit_delete_company():
    if not delete_company_var.get():
        return
    if messagebox.askyesno("Confirm", "This deletes the company and ALL its applications/rounds. Continue?"):
        Company.delete(company_map[delete_company_var.get()])
        refresh_all_dropdowns()
        messagebox.showinfo("Deleted", "Company deleted.")

ttk.Button(inner5, text="Delete Company", style="Danger.TButton", command=submit_delete_company).pack(anchor="w", pady=(10, 15))

delete_app_var, delete_app_dropdown = labeled_combo(inner5, "Delete Application", width=32)

def submit_delete_application():
    if not delete_app_var.get():
        return
    if messagebox.askyesno("Confirm", "This deletes the application and its interview rounds. Continue?"):
        Application.delete(application_map[delete_app_var.get()])
        refresh_all_dropdowns()
        messagebox.showinfo("Deleted", "Application deleted.")

ttk.Button(inner5, text="Delete Application", style="Danger.TButton", command=submit_delete_application).pack(anchor="w", pady=(10, 0))


# ==================================================
# PAGE: Insights
# ==================================================
insights_frame = tk.Frame(content, bg=COLOR_BG)
frames["insights"] = insights_frame

page_header(insights_frame, "Insights", "Stale applications, repeat rejections, and quick stats")

insights_card = card(insights_frame)
insights_card.pack(fill="both", expand=True, padx=30, pady=(0, 25))

insights_toolbar = tk.Frame(insights_card, bg=COLOR_CARD)
insights_toolbar.pack(fill="x", padx=20, pady=15)

insights_tree = ttk.Treeview(insights_card, show="headings")
insights_tree.pack(fill="both", expand=True, padx=20, pady=(0, 20))

def show_in_insights(columns, rows):
    insights_tree.delete(*insights_tree.get_children())
    insights_tree["columns"] = columns
    for col in columns:
        insights_tree.heading(col, text=col.replace("_", " ").title())
        insights_tree.column(col, width=160, anchor="w")
    for row in rows or []:
        insights_tree.insert("", "end", values=row)

def load_stale():
    show_in_insights(("company", "role", "applied", "days_pending"), queries.stale_applications())

def load_rejections():
    show_in_insights(("company", "rejected_rounds"), queries.companies_with_multiple_rejections())

def load_summary():
    show_in_insights(("status", "total"), queries.status_summary())

search_var = tk.StringVar()

def load_search():
    pattern = search_var.get().strip()
    if not pattern:
        messagebox.showerror("Error", "Enter a search pattern (e.g. Tech%).")
        return
    show_in_insights(("company", "role", "status", "applied"), queries.search_by_company_name(pattern))

ttk.Button(insights_toolbar, text="Stale Applications", style="Ghost.TButton", command=load_stale).pack(side="left", padx=(0, 8))
ttk.Button(insights_toolbar, text="2+ Rejections", style="Ghost.TButton", command=load_rejections).pack(side="left", padx=8)
ttk.Button(insights_toolbar, text="Status Summary", style="Ghost.TButton", command=load_summary).pack(side="left", padx=8)

search_entry = tk.Entry(insights_toolbar, textvariable=search_var, font=FONT_BODY, width=22,
                         relief="solid", bd=1, highlightthickness=1, highlightbackground=COLOR_BORDER)
search_entry.pack(side="left", padx=(25, 8), ipady=4)
ttk.Button(insights_toolbar, text="Search Company", style="Accent.TButton", command=load_search).pack(side="left")


# ==================================================
# Sidebar navigation buttons
# ==================================================
add_nav_button("overview", "Pipeline", "📊")
add_nav_button("add", "Add Data", "➕")
add_nav_button("manage", "Manage", "⚙")
add_nav_button("insights", "Insights", "🔍")

tk.Frame(sidebar, bg=COLOR_SIDEBAR).pack(fill="both", expand=True)  # spacer
tk.Label(sidebar, text="Daniya Muhammed", font=("Segoe UI", 9, "bold"),
         bg=COLOR_SIDEBAR, fg="white").pack(anchor="w", padx=20, pady=(0, 2))
tk.Label(sidebar, text="Python + MySQL project", font=("Segoe UI", 8),
         bg=COLOR_SIDEBAR, fg="#9AA5C0").pack(anchor="w", padx=20, pady=(0, 20))


# ==================================================
# Shared dropdown refresh logic
# ==================================================
company_map = {}
application_map = {}
application_obj_map = {}

def refresh_all_dropdowns():
    global company_map, application_map, application_obj_map

    companies = Company.get_all()
    company_map = {f"{c.id}: {c.name}": c.id for c in companies}
    values = list(company_map.keys())
    app_company_dropdown["values"] = values
    delete_company_dropdown["values"] = values

    apps = Application.get_all()
    application_map = {f"{a.id}: {a.role}": a.id for a in apps}
    application_obj_map = {f"{a.id}: {a.role} ({a.status})": a for a in apps}
    round_app_dropdown["values"] = list(application_map.keys())
    delete_app_dropdown["values"] = list(application_map.keys())
    update_app_dropdown["values"] = list(application_obj_map.keys())

    refresh_pipeline()


if __name__ == "__main__":
    create_tables()
    refresh_all_dropdowns()
    show_frame("overview")
    root.mainloop()