import tkinter as tk
from tkinter import ttk, messagebox
import logging
from datetime import datetime

from tracker.manager import SessionManager
from visualization.plotter import StudyPlotter
from config import DIFFICULTY_LEVELS
from utils.exceptions import StudyTrackerError, EmptyDatasetError, DataFileNotFoundError
from analysis.stats import StudyAnalyzer

logger = logging.getLogger(__name__)

class StudyTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Study Tracker")
        self.root.geometry("900x700")
        self.root.configure(bg="#f4f7f6")
        
        self.manager = SessionManager()
        self.plotter = StudyPlotter()
        self.analyzer = StudyAnalyzer()

        self._setup_styles()
        self._build_ui()
        self.refresh_data()

    def _setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")
        
        # Colors
        self.colors = {
            "primary": "#2c3e50",
            "secondary": "#34495e",
            "accent": "#3498db",
            "success": "#27ae60",
            "background": "#f4f7f6",
            "white": "#ffffff",
            "text": "#2c3e50"
        }

        # Configure Frame Style
        self.style.configure("TFrame", background=self.colors["background"])
        self.style.configure("Card.TFrame", background=self.colors["white"], relief="flat", borderwidth=1)
        
        # Configure Label Style
        self.style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"), background=self.colors["background"], foreground=self.colors["primary"])
        self.style.configure("SubHeader.TLabel", font=("Segoe UI", 12, "bold"), background=self.colors["white"], foreground=self.colors["secondary"])
        self.style.configure("Value.TLabel", font=("Segoe UI", 24, "bold"), background=self.colors["white"], foreground=self.colors["accent"])
        self.style.configure("StatLabel.TLabel", font=("Segoe UI", 10), background=self.colors["white"], foreground="#7f8c8d")
        
        # Configure Entry
        self.style.configure("TEntry", padding=10)
        
        # Treeview Style
        self.style.configure("Treeview", 
            background="#ffffff", 
            foreground="#2c3e50", 
            rowheight=35, 
            fieldbackground="#ffffff",
            font=("Segoe UI", 10)
        )
        self.style.map("Treeview", background=[('selected', self.colors["accent"])])
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#e0e0e0", relief="flat")

    def _build_ui(self):
        # Main Container
        self.main_container = ttk.Frame(self.root, padding="20")
        self.main_container.pack(fill="both", expand=True)

        # Header
        header_frame = ttk.Frame(self.main_container)
        header_frame.pack(fill="x", pady=(0, 20))
        ttk.Label(header_frame, text="Learning Dashboard", style="Header.TLabel").pack(side="left")
        
        # --- Stats Cards Row ---
        stats_frame = ttk.Frame(self.main_container)
        stats_frame.pack(fill="x", pady=(0, 20))
        
        self.cards = {}
        for i, (label, key) in enumerate([("Total Hours", "total_hours"), ("Sessions", "session_count"), ("Avg. Duration", "avg_duration"), ("Top Subject", "top_subject")]):
            card = ttk.Frame(stats_frame, style="Card.TFrame", padding="15")
            card.pack(side="left", fill="both", expand=True, padx=5)
            
            ttk.Label(card, text=label, style="StatLabel.TLabel").pack(anchor="w")
            var = tk.StringVar(value="0")
            self.cards[key] = var
            ttk.Label(card, textvariable=var, style="Value.TLabel").pack(anchor="w", pady=(5, 0))

        # --- Content Area (Forms and Table) ---
        content_frame = ttk.Frame(self.main_container)
        content_frame.pack(fill="both", expand=True)
        
        # Form Strip (Horizontal)
        form_frame = ttk.Frame(content_frame, style="Card.TFrame", padding="20")
        form_frame.pack(fill="x", pady=(0, 20))
        
        # Subject Input
        input_inner = tk.Frame(form_frame, bg="white")
        input_inner.pack(fill="x")
        
        tk.Label(input_inner, text="Subject", bg="white", font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w", padx=5)
        self.subject_var = tk.StringVar()
        self.subject_entry = ttk.Entry(input_inner, textvariable=self.subject_var, width=25)
        self.subject_entry.grid(row=1, column=0, padx=5, pady=(5, 0))

        # Duration Input
        tk.Label(input_inner, text="Duration (min)", bg="white", font=("Segoe UI", 9, "bold")).grid(row=0, column=1, sticky="w", padx=5)
        self.duration_var = tk.StringVar()
        ttk.Entry(input_inner, textvariable=self.duration_var, width=15).grid(row=1, column=1, padx=5, pady=(5, 0))

        # Difficulty Input
        tk.Label(input_inner, text="Difficulty", bg="white", font=("Segoe UI", 9, "bold")).grid(row=0, column=2, sticky="w", padx=5)
        self.difficulty_var = tk.StringVar(value=DIFFICULTY_LEVELS[1] if DIFFICULTY_LEVELS else "")
        difficulty_combo = ttk.Combobox(input_inner, textvariable=self.difficulty_var, values=DIFFICULTY_LEVELS, state="readonly", width=15)
        difficulty_combo.grid(row=1, column=2, padx=5, pady=(5, 0))

        # Submit Button
        submit_btn = tk.Button(input_inner, text="Log Session", command=self.add_session, 
                              bg=self.colors["success"], fg="white", font=("Segoe UI", 10, "bold"), 
                              relief="flat", padx=20, cursor="hand2")
        submit_btn.grid(row=1, column=3, padx=15, pady=(5, 0))

        # --- History Table ---
        history_frame = ttk.Frame(content_frame, style="Card.TFrame", padding="1")
        history_frame.pack(fill="both", expand=True)
        
        # Table Header/Title
        table_title_pane = tk.Frame(history_frame, bg="white", padx=10, pady=10)
        table_title_pane.pack(fill="x")
        ttk.Label(table_title_pane, text="Recent Activities", style="SubHeader.TLabel").pack(side="left")
        
        # Goal Setting
        goal_frame = tk.Frame(table_title_pane, bg="white")
        goal_frame.pack(side="right", padx=10)
        
        # Info Label for Difficulty Logic
        logic_lbl = tk.Label(goal_frame, text="ⓘ Smart Weights: Hard(1.3x) | Med(1.0x) | Easy(0.7x)", 
                            bg="#fcf8e3", fg="#8a6d3b", font=("Segoe UI", 7, "italic"), padx=5)
        logic_lbl.pack(side="top", pady=(0, 2))
        
        input_sub_frame = tk.Frame(goal_frame, bg="white")
        input_sub_frame.pack(side="top")
        
        tk.Label(input_sub_frame, text="Daily Goal (min):", bg="white", font=("Segoe UI", 8)).pack(side="left")
        self.goal_var = tk.IntVar(value=120)
        self.goal_spin = ttk.Spinbox(input_sub_frame, from_=30, to=480, increment=30, textvariable=self.goal_var, width=5)
        self.goal_spin.pack(side="left", padx=5)

        # Chart Buttons
        btn_prod = tk.Button(table_title_pane, text="Productivity Gap", command=self.show_productivity_stats,
                             bg=self.colors["accent"], fg="white", font=("Segoe UI", 9), relief="flat", padx=10)
        btn_prod.pack(side="right", padx=5)
        
        btn_subject = tk.Button(table_title_pane, text="Subject Split", command=self.show_subject_stats,
                               bg=self.colors["accent"], fg="white", font=("Segoe UI", 9), relief="flat", padx=10)
        btn_subject.pack(side="right", padx=2)

        # The Treeview
        columns = ("timestamp", "subject", "duration", "difficulty")
        self.tree = ttk.Treeview(history_frame, columns=columns, show="headings")
        
        self.tree.heading("timestamp", text="DATE & TIME")
        self.tree.heading("subject", text="SUBJECT")
        self.tree.heading("duration", text="DURATION")
        self.tree.heading("difficulty", text="DIFFICULTY")
        
        self.tree.column("timestamp", width=200)
        self.tree.column("subject", width=300)
        self.tree.column("duration", width=100, anchor="center")
        self.tree.column("difficulty", width=100, anchor="center")
        
        self.tree.pack(fill="both", expand=True)

        # Status Bar
        self.status_var = tk.StringVar(value="System Ready")
        status_bar = tk.Label(self.root, textvariable=self.status_var, bd=1, relief="sunken", anchor="w", 
                             bg="#e0e0e0", font=("Segoe UI", 8))
        status_bar.pack(side="bottom", fill="x")

    def refresh_data(self):
        """Reloads stats and table from disk."""
        try:
            # Update Stats
            stats = self.analyzer.get_summary_stats()
            self.cards["total_hours"].set(f"{stats['total_hours']}h")
            self.cards["session_count"].set(stats["session_count"])
            self.cards["avg_duration"].set(f"{stats['avg_duration']}m")
            self.cards["top_subject"].set(stats["top_subject"])
            
            # Update Table
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            sessions = self.manager.get_all_sessions()
            # Sort by timestamp descending
            sessions.sort(key=lambda x: x['timestamp'], reverse=True)
            
            for s in sessions[:50]: # Show last 50
                try:
                    dt = datetime.fromisoformat(s['timestamp'])
                    fmt_date = dt.strftime("%Y-%m-%d %H:%M")
                except:
                    fmt_date = s['timestamp']
                
                self.tree.insert("", "end", values=(fmt_date, s['subject'], f"{s['duration_minutes']} min", s['difficulty']))
        
        except (EmptyDatasetError, DataFileNotFoundError):
            # First run or empty file - set defaults
            self.cards["total_hours"].set("0h")
            self.cards["session_count"].set("0")
            self.cards["avg_duration"].set("0m")
            self.cards["top_subject"].set("N/A")
            self.status_var.set("Welcome! Start logging to see metrics.")
                
        except Exception as e:
            logger.warning(f"Refresh failed ({type(e).__name__}): {e}")
            self.status_var.set("Error updating dashboard.")

    def add_session(self):
        subject = self.subject_var.get().strip()
        duration = self.duration_var.get().strip()
        difficulty = self.difficulty_var.get()

        if not subject or not duration:
            messagebox.showwarning("Incomplete", "Please enter both subject and duration.")
            return

        try:
            self.manager.add_new_session(subject, duration, difficulty)
            self.status_var.set(f"Successfully logged {duration} min for {subject}")
            
            # Clear inputs
            self.subject_var.set("")
            self.duration_var.set("")
            
            self.refresh_data()
            self.subject_entry.focus_set()
                
        except StudyTrackerError as e:
            messagebox.showerror("Validation Error", str(e))
        except Exception as e:
            logger.error(f"UI Error: {e}")
            messagebox.showerror("Error", "Failed to save session.")

    def show_subject_stats(self):
        try:
            self.plotter.plot_subject_breakdown()
        except Exception as e:
            messagebox.showerror("Plot Error", str(e))

    def show_productivity_stats(self):
        try:
            target = self.goal_var.get()
            self.plotter.plot_productivity_gap(target=target)
        except Exception as e:
            messagebox.showerror("Analysis Error", str(e))
